"""La cadena del asistente, partida en componentes (U3.4-01).

La recuperación y el prompt ya existían en ``src/`` desde la unidad 2, pero
vivían dentro de una sola función: ``logica.responder`` recuperaba, armaba el
prompt, llamaba al modelo y deducía las fuentes en un solo bloque. Cuando algo
fallaba, el error no decía qué pieza era la culpable.

Aquí se separan los cuatro componentes de la cadena del hotel, con el mismo
contrato que la cadena del ejemplo de la lección:

- ``recuperar``: pregunta -> lista de fragmentos, cada uno con las claves
  ``fuente`` y ``texto``, ambas texto. Sin coincidencias cercanas devuelve
  una lista vacía, nunca ``None``;
- ``construir_prompt``: pregunta + fragmentos -> el texto que recibe el modelo;
- ``generar``: prompt -> la respuesta como texto;
- ``empaquetar``: respuesta + fragmentos -> ``(texto, fuentes)`` sin repetir.

``ejecutar`` une los cuatro y devuelve la pareja ``(texto, fuentes)``. El
umbral de distancia corta **antes** de generar, que es lo que exige CA-04: una
pregunta fuera del corpus no llega al modelo con contexto irrelevante.

La falta de clave se detiene en ``recuperar`` con ``ModeloNoDisponible``, no
dentro de ``crear_embeddings``: esa función lanza ``SystemExit`` —un
``BaseException``— y ningún manejador de la API lo convierte en respuesta, así
que la petición se cortaba sin cuerpo (LIM-01, resuelta en U3.2-04).

Del archivo anterior se conservan dos nombres que el resto del servicio usa:

- ``SIN_INFORMACION``, la respuesta del caso vacío (``logica.SIN_RESPUESTA``
  es un alias, para no romper la suite de la unidad 3.2);
- ``texto_de``, que normaliza el contenido que devuelve el modelo.

Sobre el modelo: ``generar`` acepta cualquier objeto con un método ``generar``
—los dobles de prueba y ``ModeloSimulado``— o un chat de LangChain con
``invoke`` devolviendo un objeto con ``content``, que es lo que entrega
``registro_rag.modelo_de_chat``. Por omisión usa el modelo real; el simulado es
el doble que permite probar toda la cadena sin red, sin clave y sin cuota.
"""

from __future__ import annotations

import logging
import re
import sys
from pathlib import Path

# Los módulos de src/ usan imports _planos_ (from recuperacion import ...),
# por lo que hay que agregar esa carpeta al path para poder importarlos.
RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))

from indexar_corpus import abrir_indice  # noqa: E402
from recuperacion import formatear_contexto  # noqa: E402

from servicio import config, fundamentacion, seguridad  # noqa: E402
from servicio.contratos import ContratoIncumplido, Fragmento, exigir  # noqa: E402

logger = logging.getLogger("servicio")


class ModeloNoDisponible(Exception):
    """El modelo pedido no puede responder ahora (U3.4-08).

    Vive aquí —y no en ``respaldo``— porque ``recuperar`` también la necesita:
    sin clave no hay embeddings de la pregunta y no se puede buscar en el
    corpus. ``respaldo`` la reexporta, así que quien la importaba de allí sigue
    funcionando, y ``errores.py`` la engancha al 503 en un solo sitio.
    """


K_POR_DEFECTO = 3

# Separación observada entre una pregunta cubierta y una que no lo está:
# check-in 0,42 y error 429 0,53 tienen respuesta; traslado 0,70, gift cards
# 0,73 y mascotas 0,74 no la tienen.
UMBRAL_DISTANCIA = 0.62

SIN_FUENTE = "desconocida"

#La cita que ``formatear_contexto`` pone delante del bloque: ``[1] Titulo · seccion
#(fuente.md)``. Solo se consume si termina en un fichero con extensión, para no
#comerse un paréntesis que sea parte de la respuesta.
PREFIJO_CITA = re.compile(r"^\[\d+\]\s*(?:.*\.(?:md|txt|docx?|pdf)\)\s*)?", re.I)

# La instrucción del prompt vive aquí, con nombre, y no dentro de la función: es
# la palanca que se ajusta y se mide (U3.4-05). Pide usar **todo** el contexto
# porque una pregunta compuesta puede tener la respuesta repartida en dos
# documentos, y quedarse con el primero es responder la mitad.
INSTRUCCION = (
    "Responde la pregunta usando todo el contexto de abajo, no solo la primera "
    "parte. Cita la fuente de cada afirmacion con su numero entre corchetes, "
    "como [1]. Si el contexto no alcanza para responder, dilo explicitamente en "
    "vez de inventar."
)

PLANTILLA = INSTRUCCION + "\n\nContexto:\n{contexto}\n\nPregunta: {pregunta}\n\nRespuesta:"

SIN_INFORMACION = (
    "No encuentro esa informacion en el manual del hotel. "
    "Consulta en recepcion para confirmarlo."
)


def texto_de(contenido) -> str:
    """Devuelve el texto de un contenido de LangChain, sea cadena o bloques.

    Solo se aceptan los formatos que el contrato del modelo permite: una
    cadena, un diccionario con ``text`` o una lista de bloques. Cualquier otra
    cosa —una respuesta envuelta en un objeto, por ejemplo— se rechaza con
    ``ContratoIncumplido`` en vez de convertirse en un texto vacío: el
    desacuerdo de tipo es justo el que la guardia tiene que nombrar.
    """
    if isinstance(contenido, str):
        return contenido.strip()

    if isinstance(contenido, dict):
        if "text" in contenido:
            return str(contenido["text"]).strip()
        raise ContratoIncumplido(
            "generar no cumple su contrato: valor: la respuesta llego envuelta "
            "en un objeto en lugar de texto"
        )

    if isinstance(contenido, (list, tuple)):
        partes = []
        for bloque in contenido:
            if isinstance(bloque, dict):
                partes.append(str(bloque.get("text", "")))
            else:
                partes.append(str(bloque))
        return "\n".join(parte for parte in partes if parte).strip()

    raise ContratoIncumplido(
        f"generar no cumple su contrato: valor: se esperaba texto y llego "
        f"{type(contenido).__name__}"
    )


def recuperar(
    pregunta: str,
    k: int = K_POR_DEFECTO,
    store=None,
    umbral: float = UMBRAL_DISTANCIA,
) -> list[dict[str, str]]:
    """Devuelve los fragmentos del manual que sirven a la pregunta.

    El contrato del componente es una lista de diccionarios con exactamente
    las claves ``fuente`` y ``texto``, y ambos valores texto: es lo que espera
    ``construir_prompt`` y lo que guarda ``empaquetar`` para citar.

    ``store`` permite inyectar un índice ya abierto (lo usan las pruebas y los
    escenarios); sin él se reconecta al índice persistido, sin reindexar.

    Sin ``GEMINI_API_KEY`` no se abre el índice: los embeddings de la pregunta
    también la necesitan, y el intento terminaba en ``SystemExit`` dentro de
    ``crear_embeddings``, que la API no puede atrapar. Se comprueba antes y se
    falla a la vista con ``ModeloNoDisponible``, que ``errores.py`` traduce a un
    503 con ``{codigo, mensaje}``.
    """
    if k < 1:
        raise ValueError("k debe ser al menos 1")

    if store is None:
        if not config.modelo_configurado():
            raise ModeloNoDisponible("falta GEMINI_API_KEY")
        store = abrir_indice()

    pares = store.similarity_search_with_score(pregunta, k=k)
    return [
        {
            "fuente": str(documento.metadata.get("fuente", SIN_FUENTE)),
            "texto": str(documento.page_content),
            "titulo": str(documento.metadata.get("titulo") or ""),
            "seccion": str(documento.metadata.get("seccion") or ""),
        }
        for documento, distancia in pares
        if distancia <= umbral
    ]


def _chunks(fragmentos: list[dict[str, str]]):
    """Traduce los fragmentos al objeto que espera ``formatear_contexto``.

    El formateador del Módulo 2 numera los chunks y devuelve el mapa de citas,
    así que se le entrega un objeto con la misma forma (``metadata`` y
    ``page_content``) en vez de repetir aquí el formato ``[1] ...``. La metadata
    viaja entera: si el índice trae título y sección, la cita los dice.
    """
    from types import SimpleNamespace

    return [
        SimpleNamespace(
            metadata={
                clave: fragmento[clave]
                for clave in ("fuente", "titulo", "seccion")
                if fragmento.get(clave)
            },
            page_content=fragmento["texto"],
        )
        for fragmento in fragmentos
    ]


def construir_prompt(pregunta: str, fragmentos: list[dict[str, str]]) -> str:
    """Arma el texto que se le entrega al modelo.

    Devuelve una cadena, también cuando no hay fragmentos: el caso vacío lo
    resuelve ``ejecutar`` antes de llamar al modelo, para no gastar cuota en
    preguntas que el corpus no cubre.
    """
    contexto, _ = formatear_contexto(_chunks(fragmentos))
    return PLANTILLA.format(contexto=contexto, pregunta=pregunta)


def generar(prompt: str, modelo=None) -> str:
    """Devuelve la respuesta del modelo, siempre como texto.

    Acepta un doble con ``generar`` o un chat de LangChain con ``invoke``: los
    dos formatos existen en el repositorio, y el componente no debería obligar
    a quien lo usa a adaptar su objeto.

    Sin ``modelo`` usa el simulado, nunca el real: quien quiera la pieza real la
    pide a ``servicio/respaldo.elegir_modelo()`` y la pasa. Así ninguna prueba
    ni script puede llamar a Gemini por descuido.
    """
    if modelo is None:
        modelo = ModeloSimulado()

    if hasattr(modelo, "generar"):
        contenido = modelo.generar(prompt)
    else:
        contenido = getattr(modelo.invoke(prompt), "content", "")

    return texto_de(contenido)


def empaquetar(texto: str, fragmentos: list[dict[str, str]]) -> tuple[str, list[str]]:
    """Devuelve el texto y las fuentes, sin repetir.

    Las fuentes salen ordenadas y sin repetir: dos fragmentos del mismo
    documento son un solo documento citado.
    """
    fuentes = sorted({fragmento["fuente"] for fragmento in fragmentos})
    return texto, fuentes


def sin_fragmentos_sospechosos(fragmentos: list[dict[str, str]]):
    """Descarta los fragmentos que traen órdenes como si fueran datos.

    Es la defensa contra la inyección indirecta: si una orden entra escondida en
    el corpus, el fragmento no llega al prompt. El registro anota la regla que
    saltó, nunca el texto del fragmento.
    """
    limpios = []
    for fragmento in fragmentos:
        regla = seguridad.detectar_inyeccion(fragmento["texto"])
        if regla:
            logger.warning("fragmento descartado regla=%s", regla)
        else:
            limpios.append(fragmento)
    return limpios


def ejecutar(
    pregunta: str,
    modelo=None,
    k: int = K_POR_DEFECTO,
    store=None,
    umbral: float = UMBRAL_DISTANCIA,
) -> tuple[str, list[str]]:
    """Recorre la cadena completa y devuelve ``(texto, fuentes)``.

    En las dos fronteras se comprueba el contrato: lo que entrega ``recuperar``
    y lo que entrega el modelo. Si alguno se apartó de lo prometido, la cadena
    se detiene ahí y ``ContratoIncumplido`` nombra al componente y al campo, que
    es lo que evita el descenso de cinco niveles para encontrar un renombre.

    Hay tres puntos de control de seguridad: la pregunta antes de recuperar, los
    fragmentos después de recuperarlos y el texto del modelo antes de devolverlo.
    El orden importa: el contrato se comprueba **antes** de que el filtro toque
    los fragmentos, para que un recuperador con otra forma se rechace con el
    error que nombra al componente y no con un ``KeyError``.

    Con la lista de fragmentos vacía se responde sin generar: es el caso que
    CA-04 exige y el que evita que una pregunta fuera de alcance llegue al
    modelo con contexto que no le sirve.
    """
    regla = seguridad.detectar_inyeccion(pregunta)
    if regla:
        logger.warning(
            "pregunta rechazada regla=%s longitud=%d", regla, len(pregunta)
        )
        return seguridad.RECHAZO, []

    fragmentos = recuperar(pregunta, k=k, store=store, umbral=umbral)
    exigir(list[Fragmento], fragmentos, "recuperar")
    fragmentos = sin_fragmentos_sospechosos(fragmentos)

    if not fragmentos:
        return SIN_INFORMACION, []

    texto = generar(construir_prompt(pregunta, fragmentos), modelo=modelo)
    exigir(str, texto, "generar")

    if not texto:
        # Sin texto no hay respuesta que mostrar: se informa el caso negativo
        # en vez de devolver una cadena vacia que el sitio pintaria en blanco.
        return SIN_INFORMACION, []

    texto = seguridad.limpiar_salida(texto, internos=[INSTRUCCION])
    problemas = fundamentacion.problemas_de_respaldo(
        texto, fragmentos, SIN_INFORMACION
    )
    if problemas:
        # La limpieza va primero a proposito: se comprueba lo que de verdad
        # saldria. El registro guarda los codigos de las reglas, nunca el texto
        # de la respuesta ni el dato inventado.
        codigos = ",".join(codigo for codigo, _ in problemas)
        logger.warning("respuesta sin respaldo codigos=%s", codigos)
        return SIN_INFORMACION, []
    return empaquetar(texto, fragmentos)


class ModeloSimulado:
    """Hace de modelo sin red ni clave: responde con el primer parrafo util.

    Es el doble que permite probar la cadena entera sin cuota. Reconoce el
    contexto tal como lo numera ``formatear_contexto`` (``[1] ...``) y devuelve
    el primer párrafo con contenido de cada bloque: el encabezado del documento
    no es una respuesta, el dato está debajo.

    ``nombre`` es lo que ``/salud`` publica como modelo activo: el doble se ve.
    """

    nombre = "simulado"

    def generar(self, prompt: str) -> str:
        instruccion, _, resto = prompt.partition("Contexto:\n")
        contexto, _, _ = resto.partition("\n\nPregunta:")
        parrafos = _parrafos_del_contexto(contexto)
        if not parrafos:
            return SIN_INFORMACION
        if "todo el contexto" in instruccion:
            return " ".join(parrafos)
        return parrafos[0]


def _parrafos_del_contexto(contexto: str) -> list[str]:
    """Primer párrafo con contenido de cada bloque numerado del contexto."""
    bloques, actual = [], []
    for linea in contexto.splitlines():
        if linea.startswith("[") and "] " in linea:
            if actual:
                bloques.append(actual)
            #La cita delante del bloque no es contenido: se quita para que el
            #doble no devuelva la etiqueta como si fuera la respuesta.
            contenido = PREFIJO_CITA.sub("", linea)
            actual = [contenido] if contenido else []
        elif actual:
            actual.append(linea)
    if actual:
        bloques.append(actual)

    parrafos = []
    for lineas in bloques:
        for parrafo in "\n".join(lineas).split("\n\n"):
            texto = " ".join(parrafo.split())
            if texto and not texto.startswith("#"):
                parrafos.append(texto)
                break
    return parrafos


if __name__ == "__main__":
    # Demostración sin red: la cadena completa con el modelo simulado.
    print(ejecutar("¿A qué hora puedo hacer el check-in?", modelo=ModeloSimulado()))
