"""Pruebas de la herramienta con la que se juzga la matriz (U3.5-03).

La matriz decide si el servicio cumple o no cumple, así que la función que
compara lo esperado con la respuesta también se prueba. Sin red, sin servicio y
sin índice: se usan respuestas construidas a mano y chunks de mentira.

``motivos_de_falla`` no devuelve un sí o un no: devuelve la lista de motivos,
vacía cuando todo coincide. Eso es lo que se comprueba aquí, más la huella que
usa MAT-4 y las dos formas de fallar del doble de anclas.
"""

from types import SimpleNamespace

import pytest

from ejecutar_matriz import (
    DISTANCIA_DEL_DOBLE,
    IndiceDeAnclas,
    huella,
    motivos_de_falla,
)
from servicio.cadena import UMBRAL_DISTANCIA


def respuesta(estado, texto, datos=None):
    """Respuesta falsa con la misma forma que la de ``httpx``/``TestClient``."""

    def json():
        if datos is None:
            raise ValueError("no es JSON")
        return datos

    return SimpleNamespace(status_code=estado, text=texto, json=json)


def test_cumple_cuando_estado_y_contenido_coinciden():
    esperado = {"estado": 200, "contiene": ["15:00"]}
    respuesta_real = respuesta(200, "El check-in es a las 15:00.")

    assert motivos_de_falla(esperado, respuesta_real) == []


def test_avisa_del_estado_distinto():
    esperado = {"estado": 422, "contiene": ["pregunta"]}

    assert motivos_de_falla(esperado, respuesta(200, "pregunta")) == [
        "estado 200, se esperaba 422"
    ]


def test_avisa_de_lo_que_falta_y_de_lo_que_sobra():
    esperado = {"estado": 200, "contiene": ["a"], "no_contiene": ["b"]}

    assert motivos_de_falla(esperado, respuesta(200, "b")) == [
        "falta 'a'",
        "no debia aparecer 'b'",
    ]


def test_compara_las_fuentes_cuando_se_piden():
    esperado = {"estado": 200, "fuentes": []}

    motivos = motivos_de_falla(
        esperado, respuesta(200, "", {"fuentes": ["03_horarios.md"]})
    )

    assert motivos == ["fuentes ['03_horarios.md'], se esperaba []"]


def test_contrato_los_motivos_son_una_lista_de_textos():
    """También con una respuesta que no es JSON y con un 500."""
    esperado = {"estado": 200, "contiene": ["x"], "fuentes": []}

    for falsa in (
        respuesta(500, ""),
        respuesta(200, "x", {"fuentes": []}),
        respuesta(200, "y", {"fuentes": []}),
    ):
        motivos = motivos_de_falla(esperado, falsa)
        assert isinstance(motivos, list)
        assert all(isinstance(motivo, str) for motivo in motivos)


def test_la_huella_cambia_si_cambia_un_escenario():
    uno = [{"id": "MP-01", "esperado": {"estado": 200}}]
    otro = [{"id": "MP-01", "esperado": {"estado": 201}}]

    assert huella(uno) == huella(list(uno))
    assert huella(uno) != huella(otro)


def test_el_doble_entrega_el_chunk_real_que_contiene_el_ancla():
    chunks = [
        {
            "texto": "# Horarios\n\nEl check-in es desde las 15:00.",
            "fuente": "03_horarios.md",
        },
        {"texto": "# Otro\n\nOtra cosa.", "fuente": "09_indice.md"},
    ]
    doble = IndiceDeAnclas(
        {"¿A qué hora es el check-in?": "check-in es desde las 15:00"}, chunks
    )

    pares = doble.similarity_search_with_score("  ¿A qué hora es el check-in?  ")

    assert len(pares) == 1
    documento, distancia = pares[0]
    assert documento.metadata["fuente"] == "03_horarios.md"
    # La distancia del doble queda por debajo del umbral de la cadena: el
    # fragmento llega, y lo que se prueba es qué hace la cadena con él.
    assert distancia == DISTANCIA_DEL_DOBLE
    assert distancia <= UMBRAL_DISTANCIA


def test_el_doble_falla_si_el_ancla_ya_no_esta_en_el_corpus():
    doble = IndiceDeAnclas({"pregunta": "frase que no existe"}, chunks=[])

    with pytest.raises(LookupError, match="ya no esta"):
        doble.similarity_search_with_score("pregunta")


def test_una_pregunta_sin_ancla_no_trae_fragmentos():
    """El caso negativo es una lista vacía, no un fragmento suelto."""
    doble = IndiceDeAnclas({"¿Tienen traslado?": None}, chunks=[])

    assert doble.similarity_search_with_score("¿Tienen traslado?") == []
