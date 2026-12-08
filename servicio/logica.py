"""La funcionalidad del hotel, sin nada de HTTP.

Desde U3.4-01 la cadena vive en ``servicio/cadena.py``, partida en los cuatro
componentes que la lección 01 de la unidad describe —``recuperar``,
``construir_prompt``, ``generar`` y ``empaquetar``— y unida por ``ejecutar``.
Este módulo conserva lo que solo necesita la API:

- el **catálogo del corpus**, que alimenta ``GET /documentos``;
- ``responder``, que ahora **solo delega** en la cadena y traduce la pareja
  ``(texto, fuentes)`` al contrato HTTP del servicio.

Lo que sigue viviendo en ``src/`` desde la unidad 2 es la recuperación real:
``abrir_indice`` reconecta al índice persistido (nunca ``from_documents``, que
recalcularía embeddings y gastaría cuota) y ``formatear_contexto`` numera los
chunks para que el prompt pueda pedir citas.

Medido sobre el índice real de ``vectorstore/`` (distancia, menor es mejor):
check-in 0,42 y error 429 0,53 tienen respuesta en el corpus; traslado 0,70,
gift cards 0,73 y mascotas 0,74 no la tienen. Con el umbral en 0,62 los dos
primeros pasan y los tres últimos se cortan sin generar.
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

# Los módulos de src/ usan imports _planos_ (from indexar_corpus import ...),
# por lo que hay que agregar esa carpeta al path para poder importarlos.
RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))

from indexar_corpus import CORPUS, leer_front_matter  # noqa: E402

from servicio import cadena, respaldo  # noqa: E402
from servicio.cadena import (  # noqa: E402
    K_POR_DEFECTO,
    UMBRAL_DISTANCIA,
    texto_de,
)

# El caso vacío se define en la cadena; el alias conserva el nombre que ya usan
# la suite de la unidad 3.2 y los clientes que comparan contra él.
SIN_RESPUESTA = cadena.SIN_INFORMACION

logger = logging.getLogger("servicio")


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

    Delega la secuencia completa en ``cadena.ejecutar`` y devuelve el contrato
    del servicio: un diccionario con la respuesta y la lista de fuentes.

    El modelo lo elige ``respaldo.elegir_modelo()``: si no hay ninguno
    disponible y nadie permitió el respaldo, la excepción llega a la API y se
    responde 503, en lugar de inventar una respuesta.

    ``generador`` y ``store`` se inyectan desde las pruebas para no llamar al
    modelo ni depender del índice persistido; sin ellos se usan los reales.
    """
    modelo = respaldo.elegir_modelo() if generador is None else generador
    texto, fuentes = cadena.ejecutar(
        pregunta, modelo=modelo, k=k, store=store, umbral=umbral
    )
    # Lo que sirve para depurar sin guardar lo que escribió una persona: el
    # largo de la pregunta y cuántas fuentes sostuvieron la respuesta. El texto
    # no se registra, y con él tampoco los datos personales que pueda traer.
    logger.info(
        "consulta atendida longitud=%d fuentes=%d", len(pregunta), len(fuentes)
    )
    return {"respuesta": texto, "fuentes": fuentes}

