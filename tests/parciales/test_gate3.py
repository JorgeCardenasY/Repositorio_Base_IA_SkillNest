"""Pruebas parciales del verificador del Gate 3 y de su informe.

Un verificador que siempre aprueba no mide nada: estas pruebas bajan una
evidencia a cero y comprueban que su criterio cae y que el total baja. También
fijan el orden de la decisión —no compensables, umbral y después provisional— y
que el informe lleve sus cinco secciones sin firmar «APROBADO».
"""

import pytest

import verificar_gate3 as gate3
from rubrica_gate3 import CRITERIOS, NO_COMPENSABLES, UMBRAL, nota


def resultados_completos():
    """Una evidencia entera en verde, una entrada por fuente de la rúbrica."""
    return {
        fuente: (1, 1)
        for criterio in CRITERIOS
        for fuente in criterio["fuentes"]
    }


def criterio(identificador):
    return next(c for c in CRITERIOS if c["id"] == identificador)


def test_con_toda_la_evidencia_el_puntaje_es_cien():
    filas = gate3.puntuar(resultados_completos())

    assert sum(puntos for _criterio, puntos, _evidencia in filas) == pytest.approx(100)
    assert all(puntos == c["peso"] for c, puntos, _e in filas)


def test_bajar_una_evidencia_baja_su_criterio_y_el_total():
    resultados = resultados_completos()
    resultados["demo"] = (0, 7)

    filas = gate3.puntuar(resultados)
    puntos = {c["id"]: p for c, p, _e in filas}

    # C2 tiene cuatro fuentes: demo es un cuarto de su peso.
    assert puntos["C2"] == pytest.approx(25 * 3 / 4)
    # C8 tiene tres fuentes y una es demo.
    assert puntos["C8"] == pytest.approx(10 * 2 / 3)
    assert sum(puntos.values()) < 100


def test_un_criterio_sin_evidencia_vale_cero():
    resultados = {fuente: (1, 1) for fuente in ("ficha", "decisiones")}

    filas = gate3.puntuar(resultados)
    puntos = {c["id"]: p for c, p, _e in filas}

    assert puntos["C3"] == 0
    assert puntos["C3"] != criterio("C3")["peso"]


def test_un_no_compensable_roto_anula_cien_puntos():
    resultados = resultados_completos()
    resultados["frio"] = (0, 1)

    fallan = gate3.no_compensables_que_fallan(resultados)
    veredicto = gate3.decidir(100, fallan, [])

    assert [bloqueado["id"] for bloqueado, _motivo in fallan] == ["NC-1"]
    assert veredicto[0] == "NO CUMPLE"


def test_sin_docker_un_no_compensable_no_falla_solo_queda_sin_comprobar():
    resultados = resultados_completos()
    resultados.pop("secretos")  # es la única fuente de NC-4 y no se ejecutó
    omitidas = ["frio", "stack", "ejecucion", "secretos"]

    fallan = gate3.no_compensables_que_fallan(resultados, omitidas)
    estados = gate3.estados_no_compensables(resultados, omitidas)

    assert fallan == []
    assert estados["NC-4"] == "sin comprobar en este modo: secretos"


def test_la_decision_mira_primero_los_no_compensables_y_despues_el_umbral():
    roto = [(NO_COMPENSABLES[0], "falla demo")]

    assert gate3.decidir(100, roto, [])[0] == "NO CUMPLE"
    assert gate3.decidir(UMBRAL - 1, [], [])[0] == "NO CUMPLE"
    assert gate3.decidir(UMBRAL, [], [])[0] == "PROVISIONAL"
    assert gate3.decidir(100, [], [])[0] == "PROVISIONAL"


def test_el_veredicto_nunca_dice_aprobado():
    filas = gate3.puntuar(resultados_completos())

    for modo in ("sin-docker", "docker"):
        documento = gate3.informe(modo, resultados_completos(), filas, 100, [],
                                  gate3.decidir(100, [], []))
        assert "APROBADO" not in documento
        assert "APROBADO" not in gate3.decidir(100, [], [])[0]


def test_el_informe_tiene_las_cinco_secciones():
    resultados = resultados_completos()
    filas = gate3.puntuar(resultados)
    veredicto = gate3.decidir(100, [], [])

    documento = gate3.informe("sin-docker", resultados, filas, 100, [], veredicto)

    for seccion in (
        "## Criterios",
        "## No compensables",
        "## Lo que confirma el evaluador",
        "## Entregables",
        "## Lo que este informe no demuestra",
    ):
        assert seccion in documento


def test_la_nota_del_umbral_es_cuatro():
    assert nota(UMBRAL) == 4.0
    assert nota(0) == 1.0
    assert nota(100) == 7.0
    assert nota(UMBRAL - 1) < 4.0
    assert nota(UMBRAL + 1) > 4.0


def test_leer_cifras_castiga_un_fallo_despues_de_contar():
    assert gate3.leer_cifras("PASA 7 de 7 comprobaciones cumplidas", 0) == (7, 7)
    #Contó siete de siete y aun así salió con error: algo falló después.
    assert gate3.leer_cifras("PASA 7 de 7 comprobaciones cumplidas", 1) == (7, 8)
    #Sin el sufijo que imprime el verificador, manda el código de salida.
    assert gate3.leer_cifras("PASA 7 de 7", 0) == (1, 1)
    assert gate3.leer_cifras("sin recuento", 0) == (1, 1)
    assert gate3.leer_cifras("sin recuento", 1) == (0, 1)


def test_los_omitidos_de_pytest_no_cuentan_como_fallos():
    salida = "288 passed, 3 skipped, 19 warnings in 2.29s"

    assert gate3.cifras_de_pytest(salida) == (288, 288)


def test_contrato_el_informe_siempre_declara_huella_y_resultado():
    """El contrato del informe: sin huella ni resultado no se puede auditar."""
    resultados = resultados_completos()
    filas = gate3.puntuar(resultados)
    veredicto = gate3.decidir(100, [], [])

    documento = gate3.informe("docker", resultados, filas, 100, [], veredicto)

    assert "Huella de la evidencia: " in documento
    assert "Resultado: " in documento
    assert len(gate3.huella(resultados)) == 12
