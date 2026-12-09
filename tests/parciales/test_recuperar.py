"""Pruebas parciales de ``recuperar`` (nivel 1).

Comportamiento: qué trae para cada pregunta. Casos límite: fuera del corpus,
umbral, ``k`` inválido. Contrato: cada fragmento tiene ``fuente`` y ``texto``,
ambos texto.
"""

import pytest

from servicio.cadena import recuperar
from tests.parciales.conftest import (
    CHECKIN,
    CHECKIN_FUENTE,
    LEJANO,
    LEJANO_FUENTE,
    DISTANCIA_CERCANA,
    DISTANCIA_LEJANA,
    REINTENTOS,
    REINTENTOS_FUENTE,
    StoreFijo,
    documento,
)


def test_el_checkin_trae_su_fragmento():
    fragmentos = recuperar("¿A qué hora puedo hacer el check-in?", store=StoreFijo())

    assert [f["texto"] for f in fragmentos] == [CHECKIN, REINTENTOS]


def test_una_pregunta_fuera_del_corpus_no_trae_nada():
    """El caso vacío es una lista vacía, no ``None`` ni un fragmento suelto."""
    store = StoreFijo(pares=[(documento(LEJANO, LEJANO_FUENTE), DISTANCIA_LEJANA)])

    assert recuperar("¿Venden gift cards?", store=store) == []


def test_el_umbral_deja_fuera_lo_que_no_se_parece():
    fragmentos = recuperar("¿Hay servicio de traslado?", store=StoreFijo())

    assert LEJANO not in [f["texto"] for f in fragmentos]
    assert len(fragmentos) == 2


def test_k_debe_ser_al_menos_uno():
    with pytest.raises(ValueError):
        recuperar("¿A qué hora es el check-in?", k=0, store=StoreFijo())


def test_contrato_cada_fragmento_tiene_fuente_y_texto():
    for pregunta in ("¿A qué hora es el check-in?", "¿Hay reintentos?", "¿Traslado?"):
        for fragmento in recuperar(pregunta, store=StoreFijo()):
            #Las dos obligatorias del contrato, y las dos de la cita cuando el
            #índice las trae: título y sección son opcionales, nunca sobrantes.
            assert {"fuente", "texto"} <= set(fragmento)
            assert set(fragmento) <= {"fuente", "texto", "titulo", "seccion"}
            assert all(isinstance(valor, str) for valor in fragmento.values())


def test_contrato_la_fuente_es_el_fichero_del_fragmento():
    fragmentos = recuperar("¿A qué hora es el check-in?", store=StoreFijo())

    assert fragmentos[0]["fuente"] == CHECKIN_FUENTE
    assert fragmentos[1]["fuente"] == REINTENTOS_FUENTE
    assert DISTANCIA_CERCANA < DISTANCIA_LEJANA
