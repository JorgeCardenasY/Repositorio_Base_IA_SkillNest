"""Pruebas parciales del guion de la defensa y de su medidor.

El guion es un entregable del Gate: si anuncia una demo distinta de la que se
ejecuta, o una cifra que el repositorio no dice, el evaluador lo ve en vivo.
Estas pruebas fuerzan los dos casos sin tocar `docs/defensa.md`.
"""

import re

import medir_guion

GUION_COMPLETO = """
## 1. Problema (1 min)

Una parte corta que habla del problema y de lo que se construyó para resolverlo
con una respuesta verificable y una cita del documento del que sale.

## 2. Arquitectura (2 min)

Otra parte que explica el índice, la cadena y el servicio con sus archivos.

## 3. Riesgos y límites (2 min)

La matriz, sus riesgos críticos y lo que el filtro no ve.

## 4. Demo (2 min)

- `PASO-1` Servicio vivo: responde.
- `PASO-2` Una respuesta con su fuente: cita.
- `PASO-3` El estado de un documento: ficha.
- `PASO-4` Un error uniforme: contrato.
- `PASO-5` Un ataque rechazado: filtro.
- `PASO-6` Una limitación a la vista: deriva.
- `PASO-7` Una falla honesta sin modelo: 503.

## 5. Cierre (1 min)

Lo que está y lo que sigue.
"""


def test_el_guion_del_repositorio_cumple_las_nueve():
    resultados = medir_guion.comprobar()

    assert [ok for _nombre, ok, _detalle in resultados] == [True] * 9
    assert len(resultados) == 9


def test_las_cinco_partes_suman_ocho_minutos():
    partes = medir_guion.secciones_del_guion(
        medir_guion.GUION.read_text(encoding="utf-8")
    )

    assert [parte["numero"] for parte in partes] == [1, 2, 3, 4, 5]
    assert sum(parte["minutos"] for parte in partes) == medir_guion.MINUTOS_TOTALES


def test_un_texto_sin_partes_no_cumple():
    resultados = medir_guion.comprobar("")

    assert resultados[0][1] is False
    assert resultados[1][1] is False


def test_una_parte_que_se_pasa_de_su_tiempo_falla():
    largo = "palabra " * (medir_guion.PALABRAS_POR_MINUTO + 5)
    texto = GUION_COMPLETO.replace(
        "Una parte corta que habla del problema y de lo que se construyó para resolverlo\ncon una respuesta verificable y una cita del documento del que sale.",
        largo,
    )

    resultados = dict((nombre, ok) for nombre, ok, _d in medir_guion.comprobar(texto))

    assert resultados["GUION-3 cada parte cabe en su tiempo"] is False


def test_una_cifra_inventada_falla_la_comprobacion():
    #Se cambia la cifra que haya, para que la prueba no dependa del recuento de hoy.
    texto = re.sub(
        r"\d+ pruebas", "999 pruebas",
        medir_guion.GUION.read_text(encoding="utf-8"), count=1,
    )

    resultados = dict((nombre, ok) for nombre, ok, _d in medir_guion.comprobar(texto))

    assert resultados["GUION-7 las cifras coinciden con el repositorio"] is False


def test_una_demo_con_un_titulo_distinto_falla():
    texto = medir_guion.GUION.read_text(encoding="utf-8").replace(
        "`PASO-1` Servicio vivo", "`PASO-1` Servicio arrancado"
    )

    resultados = dict((nombre, ok) for nombre, ok, _d in medir_guion.comprobar(texto))

    assert resultados["GUION-6 la demo coincide con ensayo_demo.PASOS"] is False


def test_contrato_comprobar_devuelve_nombre_booleano_y_detalle():
    for nombre, ok, detalle in medir_guion.comprobar():
        assert isinstance(nombre, str) and nombre.startswith("GUION-")
        assert isinstance(ok, bool)
        assert isinstance(detalle, str) and detalle
