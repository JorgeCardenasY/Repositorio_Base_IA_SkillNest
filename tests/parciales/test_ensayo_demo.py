"""Pruebas parciales del respaldo de la demostración.

El respaldo es el plan B de la defensa: si no está, si le faltan pasos o si es
más viejo que el script que lo genera, no sirve. Estas pruebas fuerzan los tres
casos sin tocar el archivo real.
"""

import os

import pytest

import ensayo_demo


def respaldo_valido(destino, pasos=None):
    """Escribe un respaldo con la forma que el comprobador espera."""
    ids = pasos or [paso["id"] for paso in ensayo_demo.PASOS]
    lineas = [
        "# Respaldo de la demostración del Gate 3",
        "> Ensayo del 09-12-2026 a las 08:00, sobre el commit `abc1234`.",
    ]
    lineas += [f"## {identificador} · titulo" for identificador in ids]
    destino.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    return destino


@pytest.fixture
def respaldo(monkeypatch, tmp_path):
    """Apunta el comprobador a un archivo temporal, no al del repositorio."""
    destino = tmp_path / "demo_respaldo.md"
    monkeypatch.setattr(ensayo_demo, "RESPALDO", destino)
    return destino


def test_sin_respaldo_lo_dice_y_no_finge_que_esta_bien(respaldo):
    ok, problemas = ensayo_demo.comprobar_respaldo()

    assert ok is False
    assert any("no existe" in problema for problema in problemas)


def test_un_respaldo_al_dia_pasa(respaldo):
    respaldo_valido(respaldo)

    ok, problemas = ensayo_demo.comprobar_respaldo()

    assert ok is True, problemas


def test_un_respaldo_sin_los_siete_pasos_no_sirve(respaldo):
    respaldo_valido(respaldo, pasos=["PASO-1", "PASO-2"])

    ok, problemas = ensayo_demo.comprobar_respaldo()

    assert ok is False
    assert any("faltan pasos" in problema for problema in problemas)


def test_un_respaldo_mas_viejo_que_el_script_no_sirve(respaldo):
    respaldo_valido(respaldo)
    os.utime(respaldo, (0, 0))

    ok, problemas = ensayo_demo.comprobar_respaldo()

    assert ok is False
    assert any("más viejo que ensayo_demo.py" in problema for problema in problemas)


def test_el_respaldo_sin_fecha_ni_commit_no_sirve(respaldo):
    respaldo.write_text("## PASO-1 · algo\n", encoding="utf-8")

    ok, problemas = ensayo_demo.comprobar_respaldo()

    assert ok is False
    assert any("fecha y el commit" in problema for problema in problemas)


def test_contrato_comprobar_respaldo_devuelve_booleano_y_motivos(respaldo):
    """El contrato del comprobador: (bool, lista de motivos), en los dos casos."""
    ok, problemas = ensayo_demo.comprobar_respaldo()
    assert isinstance(ok, bool) and isinstance(problemas, list)

    respaldo_valido(respaldo)
    ok, problemas = ensayo_demo.comprobar_respaldo()
    assert isinstance(ok, bool) and isinstance(problemas, list)
