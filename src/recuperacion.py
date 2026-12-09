"""Recuperación semántica y prompt dinámico con cita de fuente (U2.5-09).

Bloque 26. Dos piezas sobre el índice persistido del Bloque 24:

- ``formatear_contexto`` numera los chunks recuperados y devuelve el mapa
  ``numero -> fuente`` que después permite reconstruir la cita;
- ``construir_prompt`` recupera los ``k`` chunks más parecidos a la pregunta y
  arma el prompt final con la instrucción de citar y de admitir cuando el
  contexto no alcanza.

La conexión con Chroma es una **reconexión** (``indexar_corpus.abrir_indice``),
nunca un ``from_documents``: reindexar en cada pregunta recalcularía embeddings
que ya están en disco y gastaría cuota sin necesidad.

Sobre las citas: el modelo puede inventar un ``[7]`` cuando sólo recibió tres
fragmentos. ``descartar_citas_invalidas`` elimina esos números del texto y
devuelve la lista de los descartados, para que la respuesta no afirme haber
usado una fuente que no existe.

Uso:
    python src/recuperacion.py
"""

from __future__ import annotations

import re
from pathlib import Path

from indexar_corpus import PERSIST, abrir_indice

SIN_FUENTE = "desconocida"

PROMPT_TEMPLATE = """Responde la pregunta usando SOLO el contexto de abajo. Cita la \
fuente de cada afirmacion con su numero entre corchetes, como [1]. Si el contexto no \
alcanza para responder, dilo explicitamente en vez de inventar.

Contexto:
{contexto}

Pregunta: {pregunta}

Respuesta:"""

#Un numero entre corchetes, que es el formato de cita que pide el prompt.
PATRON_CITA = re.compile(r"\[(\d+)\]")


def cita_de_chunk(chunk) -> str:
    """Devuelve la etiqueta de cita de un chunk: título, sección y fichero.

    Con metadata completa queda ``"Titulo · Seccion (fuente.md)"``; con un índice
    viejo, sin título ni sección, queda solo el fichero, y sin ``fuente`` queda
    ``"desconocida"``. El formato es el mismo que se escribe en el contexto, para
    que el número que cita el modelo y la fuente que se devuelve digan lo mismo.
    """
    fuente = chunk.metadata.get("fuente", SIN_FUENTE)
    partes = [str(chunk.metadata[clave]) for clave in ("titulo", "seccion")
              if chunk.metadata.get(clave)]
    if not partes:
        return fuente
    return f"{' · '.join(partes)} ({fuente})"


def formatear_contexto(chunks_recuperados) -> tuple[str, dict[int, str]]:
    """Numera los chunks y devuelve ``(contexto, citas)``.

    ``citas`` tiene una entrada por chunk, con claves 1..k y la etiqueta de
    :func:`cita_de_chunk` como valor: fichero, y también título y sección cuando
    el índice los trae. El contexto repite esa etiqueta delante del texto, así
    que el modelo ve de dónde sale cada fragmento y puede citarlo.

    Si un chunk llegara sin la clave ``fuente`` (índice viejo, del Bloque 24, sin
    metadata) el valor sería ``"desconocida"``: la prueba comprueba que en el
    índice actual eso no pasa.
    """
    lineas: list[str] = []
    citas: dict[int, str] = {}

    for numero, chunk in enumerate(chunks_recuperados, start=1):
        fuente = chunk.metadata.get("fuente", SIN_FUENTE)
        etiqueta = cita_de_chunk(chunk)
        prefijo = f"[{numero}]" if etiqueta == fuente else f"[{numero}] {etiqueta}"
        lineas.append(f"{prefijo} {chunk.page_content}")
        citas[numero] = etiqueta

    return "\n\n".join(lineas), citas


def recuperar(
    pregunta: str,
    persist: Path = PERSIST,
    k: int = 3,
    store=None,
) -> list:
    """Devuelve los ``k`` chunks más parecidos a ``pregunta``.

    ``store`` permite inyectar un índice ya abierto (lo usan la evaluación y
    las pruebas); si no se pasa, se reconecta al índice persistido.
    """
    if k < 1:
        raise ValueError("k debe ser al menos 1")

    if store is None:
        store = abrir_indice(persist)

    return store.similarity_search(pregunta, k=k)


def construir_prompt(
    pregunta: str,
    persist: Path = PERSIST,
    k: int = 3,
    store=None,
) -> tuple[str, dict[int, str]]:
    """Recupera el contexto y arma el prompt, devolviendo también las citas.

    El prompt lleva la pregunta tal cual llegó: si se recorta o se reformula,
    deja de ser auditable qué se preguntó y qué se respondió.
    """
    chunks = recuperar(pregunta, persist=persist, k=k, store=store)
    contexto, citas = formatear_contexto(chunks)
    return PROMPT_TEMPLATE.format(contexto=contexto, pregunta=pregunta), citas


def citas_de_respuesta(texto: str) -> list[int]:
    """Devuelve los números citados en un texto, en orden de aparición."""
    return [int(numero) for numero in PATRON_CITA.findall(texto or "")]


def citas_invalidas(texto: str, citas: dict[int, str]) -> list[int]:
    """Números citados que no corresponden a ningún chunk recuperado."""
    validas = set(citas)
    return [numero for numero in citas_de_respuesta(texto) if numero not in validas]


def descartar_citas_invalidas(texto: str, citas: dict[int, str]) -> tuple[str, list[int]]:
    """Quita del texto las citas que apuntan a fuentes inexistentes.

    Devuelve el texto limpio y los números descartados. Una respuesta que cita
    un fragmento que no se le entregó no es una respuesta con una errata: es
    una afirmación sin respaldo, y no puede quedar en la salida.
    """
    invalidas = set(citas_invalidas(texto, citas))

    def _reemplazo(coincidencia: re.Match) -> str:
        return "" if int(coincidencia.group(1)) in invalidas else coincidencia.group(0)

    limpio = PATRON_CITA.sub(_reemplazo, texto or "")
    limpio = re.sub(r"[ \t]+([.,;])", r"\1", limpio)
    return limpio, sorted(invalidas)


def main() -> int:
    """Recupera para dos preguntas y muestra el prompt con su mapa de citas."""
    preguntas = [
        "¿A que hora puedo hacer el check-in en el Hotel Amaru?",
        "¿Que pasa si la API rechaza la credencial del cliente?",
    ]

    for pregunta in preguntas:
        prompt, citas = construir_prompt(pregunta, k=3)
        primer_bloque = next(
            (linea for linea in prompt.splitlines() if linea.startswith("[1] ")),
            "(sin contexto)",
        )
        print(pregunta)
        print(f"citas: {citas}")
        print(f"primer bloque: {primer_bloque}")
        print("-" * 60)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
