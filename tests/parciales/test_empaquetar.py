"""Pruebas parciales de ``empaquetar`` (nivel 1).

Comportamiento: devuelve el texto con las fuentes y no repite las que ya están.
Caso límite: sin fragmentos, la lista de fuentes queda vacía. Contrato: las
fuentes son una lista de textos.
"""

from servicio.cadena import empaquetar
from tests.parciales.conftest import (
    CHECKIN,
    CHECKIN_FUENTE,
    REINTENTOS,
    REINTENTOS_FUENTE,
)

RESPUESTA = "El check-in es a partir de las 15:00 [1]."


def test_devuelve_el_texto_y_las_fuentes():
    texto, fuentes = empaquetar(
        RESPUESTA,
        [
            {"fuente": CHECKIN_FUENTE, "texto": CHECKIN},
            {"fuente": REINTENTOS_FUENTE, "texto": REINTENTOS},
        ],
    )

    assert texto == RESPUESTA
    assert fuentes == [CHECKIN_FUENTE, REINTENTOS_FUENTE]


def test_no_repite_una_fuente_con_dos_fragmentos():
    """Dos fragmentos del mismo documento son un solo documento citado."""
    _, fuentes = empaquetar(
        RESPUESTA,
        [
            {"fuente": CHECKIN_FUENTE, "texto": CHECKIN},
            {"fuente": CHECKIN_FUENTE, "texto": "La salida es a las 12:00."},
        ],
    )

    assert fuentes == [CHECKIN_FUENTE]


def test_sin_fragmentos_la_lista_de_fuentes_queda_vacia():
    texto, fuentes = empaquetar(RESPUESTA, [])

    assert texto == RESPUESTA
    assert fuentes == []


def test_contrato_las_fuentes_son_una_lista_de_textos():
    _, fuentes = empaquetar(
        RESPUESTA,
        [
            {"fuente": CHECKIN_FUENTE, "texto": CHECKIN},
            {"fuente": REINTENTOS_FUENTE, "texto": REINTENTOS},
        ],
    )

    assert isinstance(fuentes, list)
    assert all(isinstance(fuente, str) for fuente in fuentes)
