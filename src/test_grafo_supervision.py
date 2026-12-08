"""Verificación del punto de supervisión humana (Bloque 32).

CMID 20446 / U2.7-06, puntos 2, 3 y 4 del checklist: el grafo se detiene de
verdad en el interrupt, se aplica la versión al aprobar, y el rechazo corre su
propio camino. Agrega los dos casos que la lección señala como los que más se
omiten: reutilizar un thread_id resuelto y reanudar con algo que no sea un
booleano.
"""

import json

import pytest

from grafo_supervision import (
    RUTA_REGISTRO,
    abrir_checkpointer_durable,
    construir_grafo,
    nuevo_thread_id,
    registrar_decision,
    resolver,
)

HUELLA = "907d6f695e74"


@pytest.fixture
def app():
    #Grafo nuevo por prueba: un InMemorySaver compartido contaminaría los casos.
    return construir_grafo()


def config_nuevo():
    return {"configurable": {"thread_id": nuevo_thread_id()}}


def test_sin_resumir_el_resultado_trae_el_interrupt_y_no_aplica(app, capsys):
    config = config_nuevo()

    resultado = app.invoke({"huella_nueva": HUELLA, "aprobado": False}, config=config)

    assert "__interrupt__" in resultado
    assert "activada" not in capsys.readouterr().out


def test_aprobar_aplica_la_version_nueva(app, capsys):
    config = config_nuevo()
    app.invoke({"huella_nueva": HUELLA, "aprobado": False}, config=config)

    resultado = resolver(app, config, True)

    assert resultado["aprobado"] is True
    assert "__interrupt__" not in resultado
    assert f"version {HUELLA} activada" in capsys.readouterr().out


def test_rechazar_mantiene_la_version_anterior(app, capsys):
    config = config_nuevo()
    app.invoke({"huella_nueva": HUELLA, "aprobado": False}, config=config)

    resultado = resolver(app, config, False)

    assert resultado["aprobado"] is False
    salida = capsys.readouterr().out
    assert "rechazada, se mantiene la anterior" in salida
    assert "activada" not in salida


def test_el_estado_pendiente_se_puede_inspeccionar(app):
    config = config_nuevo()
    app.invoke({"huella_nueva": HUELLA, "aprobado": False}, config=config)

    snapshot = app.get_state(config)

    assert snapshot.next == ("supervisar",)
    assert snapshot.interrupts[0].value == {
        "motivo": "aprobar nueva version de prompt en produccion",
        "huella_propuesta": HUELLA,
    }


def test_dos_solicitudes_no_comparten_estado(app):
    config_a, config_b = config_nuevo(), config_nuevo()
    app.invoke({"huella_nueva": "aaaaaaaaaaaa", "aprobado": False}, config=config_a)
    app.invoke({"huella_nueva": "bbbbbbbbbbbb", "aprobado": False}, config=config_b)

    resolver(app, config_a, True)

    #Aprobar una no resuelve la otra: siguen siendo dos aprobaciones distintas.
    assert app.get_state(config_b).next == ("supervisar",)
    assert app.get_state(config_b).values["huella_nueva"] == "bbbbbbbbbbbb"


def test_resolver_falla_si_el_hilo_no_tiene_nada_pendiente(app):
    config = config_nuevo()
    app.invoke({"huella_nueva": HUELLA, "aprobado": False}, config=config)
    resolver(app, config, True)

    with pytest.raises(ValueError, match="ninguna aprobacion pendiente"):
        resolver(app, config, True)


def test_resolver_no_acepta_una_decision_que_no_sea_booleana(app):
    config = config_nuevo()
    app.invoke({"huella_nueva": HUELLA, "aprobado": False}, config=config)

    #"no" es verdadero en Python: reanudar con texto activaría la versión.
    with pytest.raises(TypeError, match="True o False"):
        resolver(app, config, "no")


def test_el_checkpoint_durable_sobrevive_al_cierre(tmp_path):
    ruta_db = tmp_path / "checkpoints.db"
    config = {"configurable": {"thread_id": "despliegue-persistente"}}

    #Primer proceso: deja la aprobación pendiente y cierra la conexión.
    with abrir_checkpointer_durable(ruta_db) as checkpointer:
        app = construir_grafo(checkpointer)
        app.invoke({"huella_nueva": HUELLA, "aprobado": False}, config=config)

    assert ruta_db.exists()

    #Segundo proceso: el hilo sigue pendiente aunque el grafo es otro objeto.
    with abrir_checkpointer_durable(ruta_db) as checkpointer:
        app_reabierto = construir_grafo(checkpointer)
        assert app_reabierto.get_state(config).next == ("supervisar",)
        assert resolver(app_reabierto, config, True)["aprobado"] is True


def test_la_decision_queda_registrada_en_el_jsonl(tmp_path):
    ruta = tmp_path / "registro.jsonl"

    registrar_decision(ruta, "despliegue-1", HUELLA, True)
    registrar_decision(ruta, "despliegue-2", HUELLA, False)

    lineas = [json.loads(linea) for linea in ruta.read_text().splitlines()]
    assert [linea["aprobado"] for linea in lineas] == [True, False]
    assert all(linea["huella_prompt"] == HUELLA for linea in lineas)
    #La evidencia real que se entrega existe y tiene los dos caminos.
    entregada = RUTA_REGISTRO.read_text().splitlines()
    assert len(entregada) >= 2
