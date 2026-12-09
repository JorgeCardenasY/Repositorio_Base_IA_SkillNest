"""La funcionalidad del hotel, sin nada de HTTP.

La recuperación y el prompt ya existen en ``src/`` desde la unidad 2. Aquí se
reutilizan tal cual —``abrir_indice``, ``formatear_contexto`` y
``PROMPT_TEMPLATE``— y se agregan las dos cosas que solo necesita el servicio:

- **un umbral de similitud**: ``src/recuperacion.py`` pide los k chunks más
  parecidos aunque ninguno se parezca, y con el corpus del hotel eso hace que
  una pregunta fuera de alcance llegue al modelo con contexto irrelevante. El
  umbral corta antes de generar, que es lo que exige CA-04;
- **la normalización del contenido**: Gemini puede devolver la respuesta como
  bloques de texto y no como una cadena, y el contrato del servicio es una
  cadena.

Medido sobre el índice real de ``vectorstore/`` (distancia, menor es mejor):
check-in 0,42 y error 429 0,53 tienen respuesta en el corpus; traslado 0,70,
gift cards 0,73 y mascotas 0,74 no la tienen. Con el umbral en 0,62 los dos
primeros pasan y los tres últimos se cortan sin generar.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Los módulos de src/ usan imports _planos_ (from indexar_corpus import ...),
# por lo que hay que agregar esa carpeta al path para poder importarlos.
RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))

from indexar_corpus import CORPUS, abrir_indice, leer_front_matter  # noqa: E402
from recuperacion import PROMPT_TEMPLATE, formatear_contexto  # noqa: E402
from registro_rag import modelo_de_chat  # noqa: E402

K_POR_DEFECTO = 3

# Separación observada entre una pregunta cubierta y una que no lo está.
UMBRAL_DISTANCIA = 0.62

SIN_RESPUESTA = (
    "No encuentro esa informacion en el manual del hotel. "
    "Consulta en recepcion para confirmarlo."
)


def texto_de(contenido) -> str:
    """Devuelve el texto de un contenido de LangChain, sea cadena o bloques."""
    if isinstance(contenido, str):
        return contenido.strip()
    if isinstance(contenido, dict):
        return str(contenido.get("text", "")).strip()

    partes = []
    for bloque in contenido or []:
        if isinstance(bloque, dict):
            partes.append(str(bloque.get("text", "")))
        else:
            partes.append(str(bloque))
    return "\n".join(parte for parte in partes if parte).strip()


def listar_documentos(corpus: Path = CORPUS) -> list[dict[str, str]]:
    """Devuelve el catálogo del corpus, ordenado por nombre de fichero."""
    documentos = []
    for ruta in sorted(corpus.glob("*.md")):
        front, _ = leer_front_matter(ruta.read_text(encoding="utf-8"))
        documentos.append(
            {
                "nombre": ruta.name,
                "titulo": front.get("titulo", ruta.stem),
                "seccion": front.get("seccion", "sin seccion"),
            }
        )
    return documentos


def documento(nombre: str, corpus: Path = CORPUS) -> dict[str, str] | None:
    """Devuelve un documento del catálogo, o ``None`` si no existe.

    El nombre se compara contra el catálogo y no contra el disco: así un nombre
    con formato válido pero inventado termina en 404 y no en una lectura de más.
    """
    for datos in listar_documentos(corpus):
        if datos["nombre"] == nombre:
            return datos
    return None


def responder(
    pregunta: str,
    k: int = K_POR_DEFECTO,
    generador=None,
    store=None,
    umbral: float = UMBRAL_DISTANCIA,
) -> dict[str, object]:
    """Responde una duda del huésped con las fuentes que la respaldan.

    ``generador`` y ``store`` se inyectan desde las pruebas para no llamar al
    modelo ni depender del índice persistido; sin ellos se usan los reales.
    """
    store = abrir_indice() if store is None else store

    pares = store.similarity_search_with_score(pregunta, k=k)
    chunks = [doc for doc, distancia in pares if distancia <= umbral]
    if not chunks:
        # Nada del corpus se parece lo suficiente: se responde sin generar y
        # sin citar fuentes, que es exactamente lo que pide CA-04.
        return {"respuesta": SIN_RESPUESTA, "fuentes": []}

    contexto, citas = formatear_contexto(chunks)
    prompt = PROMPT_TEMPLATE.format(contexto=contexto, pregunta=pregunta)

    chat = modelo_de_chat() if generador is None else generador
    texto = texto_de(chat.invoke(prompt).content)

    conocidos = {datos["nombre"] for datos in listar_documentos()}
    fuentes = sorted({fuente for fuente in citas.values() if fuente in conocidos})

    if not texto:
        # Sin texto no hay respuesta que mostrar: se informa el caso negativo
        # en vez de devolver un campo vacio que el sitio pintaria en blanco.
        return {"respuesta": SIN_RESPUESTA, "fuentes": []}

    return {"respuesta": texto, "fuentes": fuentes}

