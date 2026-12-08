"""Verificación de la matriz de riesgos (Bloque 32).

CMID 20446 / U2.7-06, puntos 5 y 6 del checklist, más las tres condiciones que
la lección exige siempre: al menos cinco riesgos no genéricos, todo ALTO o
CRÍTICO con punto de supervisión y al menos dos mitigaciones apuntando a algo
ya construido, con su número de bloque. Se comprueba además que los ficheros
citados en las mitigaciones existan de verdad.
"""

import re
from pathlib import Path

import pytest

from matriz_riesgos import (
    categoria_riesgo,
    construir_matriz,
    esta_en_el_limite,
    mitigaciones_sin_implementar,
    puntaje_riesgo,
    riesgos_sin_supervision,
)

RAIZ = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def matriz():
    return construir_matriz()


def test_la_matriz_tiene_al_menos_cinco_riesgos_no_genericos(matriz):
    assert len(matriz) >= 5

    genericos = {"seguridad", "calidad", "privacidad", "alucinacion"}
    for riesgo in matriz:
        #Un riesgo tiene que decir qué pasa y por qué vía, no una etiqueta.
        assert len(riesgo["riesgo"]) > 40
        assert riesgo["riesgo"].lower() not in genericos
    textos = [riesgo["riesgo"] for riesgo in matriz]
    assert len(set(textos)) == len(textos)


def test_hay_al_menos_un_critico_o_un_alto(matriz):
    categorias = {riesgo["categoria"] for riesgo in matriz}

    assert categorias & {"ALTO", "CRITICO"}
    #Y no todas las filas caen en la misma categoría.
    assert len(categorias) >= 2


def test_todo_alto_o_critico_tiene_punto_de_supervision(matriz):
    assert riesgos_sin_supervision(matriz) == []

    for riesgo in matriz:
        if riesgo["categoria"] in ("ALTO", "CRITICO"):
            assert riesgo["punto_supervision"].strip()


def test_al_menos_dos_mitigaciones_citan_un_bloque_construido(matriz):
    con_bloque = [
        riesgo for riesgo in matriz
        if re.search(r"Bloque \d+", riesgo["mitigacion"])
    ]

    assert len(con_bloque) >= 2


def test_los_ficheros_citados_en_las_mitigaciones_existen(matriz):
    citados = set()
    for riesgo in matriz:
        citados.update(re.findall(r"src/[\w/]+\.py", riesgo["mitigacion"]))

    assert citados, "ninguna mitigacion cita codigo del repositorio"
    for ruta in citados:
        assert (RAIZ / ruta).is_file(), f"{ruta} no existe"


def test_las_mitigaciones_pendientes_se_declaran(matriz):
    for riesgo in matriz:
        assert riesgo["estado_mitigacion"] in ("implementada", "parcial", "pendiente")
        if riesgo["estado_mitigacion"] == "pendiente":
            assert "SIN mitigacion" in riesgo["mitigacion"]


def test_puntaje_y_categoria_en_los_bordes():
    assert puntaje_riesgo(5, 4) == 20
    assert categoria_riesgo(25) == "CRITICO"
    assert categoria_riesgo(15) == "CRITICO"
    assert categoria_riesgo(14) == "ALTO"
    assert categoria_riesgo(9) == "ALTO"
    assert categoria_riesgo(8) == "MEDIO"
    assert categoria_riesgo(4) == "MEDIO"
    assert categoria_riesgo(3) == "BAJO"


def test_esta_en_el_limite_detecta_el_salto_de_categoria():
    #Con impacto 4 y probabilidad 5 no hay ningún vecino que cambie de banda.
    assert esta_en_el_limite(5, 5) is False
    #5x3 es CRITICO, pero 4x3 baja a ALTO: un punto cambia la categoría.
    assert esta_en_el_limite(5, 3) is True


def test_las_filas_al_limite_se_identifican(matriz):
    #El punto 6 del checklist: al menos alguna fila para revisar con otra persona.
    al_limite = [
        riesgo for riesgo in matriz
        if riesgo["al_limite"] and riesgo["categoria"] in ("ALTO", "CRITICO")
    ]

    assert al_limite
    assert all("al_limite" in riesgo for riesgo in matriz)


def test_cada_fila_trae_los_cuatro_campos_del_enunciado(matriz):
    for riesgo in matriz:
        assert riesgo["riesgo"] and riesgo["mitigacion"]
        assert 1 <= riesgo["probabilidad"] <= 5
        assert 1 <= riesgo["impacto"] <= 5
        assert riesgo["puntaje"] == riesgo["probabilidad"] * riesgo["impacto"]


def test_las_mitigaciones_sin_implementar_no_se_disfrazan(matriz):
    pendientes = mitigaciones_sin_implementar(matriz)

    #Si aparece una fila sin mitigación real, la matriz lo dice en voz alta.
    for riesgo in pendientes:
        assert riesgo["estado_mitigacion"] != "implementada"
        assert riesgo["mitigacion"]
