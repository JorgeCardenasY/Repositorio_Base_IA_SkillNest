"""Pruebas del respaldo y de la elección del modelo (U3.4-08).

Tres grupos: la elección (que el respaldo solo entre con permiso), el contrato
—la misma prueba para cada implementación, y la del modelo real se **omite** con
el motivo si no está disponible— y lo que ve el cliente: `/salud` y el 503.

Ninguna prueba llama a Gemini: la del modelo real se omite mientras falte la
clave, y las demás usan dobles o piden el modelo simulado.
"""

import pytest
from fastapi.testclient import TestClient

from servicio import respaldo
from servicio.cadena import SIN_INFORMACION, ModeloSimulado, construir_prompt
from servicio.main import app
from servicio.respaldo import (
    ModeloNoDisponible,
    ModeloReal,
    ModeloRespaldo,
    elegir_modelo,
)
from tests.parciales.conftest import CHECKIN, CHECKIN_FUENTE

PREGUNTA = "¿A qué hora puedo hacer el check-in?"

PROMPT = construir_prompt(PREGUNTA, [{"fuente": CHECKIN_FUENTE, "texto": CHECKIN}])
VACIO = construir_prompt(PREGUNTA, [])


@pytest.fixture(autouse=True)
def entorno_limpio(monkeypatch):
    """Cada prueba fija sus variables; ninguna lee el entorno real."""
    for variable in (
        "MODELO_ACTIVO",
        "PERMITIR_RESPALDO",
        "MODELO_CAIDO",
        "GEMINI_API_KEY",
    ):
        monkeypatch.delenv(variable, raising=False)


# --- Elección del modelo ---


def test_por_omision_atiende_el_modelo_simulado():
    assert elegir_modelo().nombre == "simulado"


def test_modelo_real_sin_clave_y_sin_permiso_falla_a_la_vista(monkeypatch):
    monkeypatch.setenv("MODELO_ACTIVO", "real")

    with pytest.raises(ModeloNoDisponible) as error:
        elegir_modelo()

    assert "GEMINI_API_KEY" in str(error.value)


def test_el_respaldo_solo_entra_si_alguien_lo_permite(monkeypatch):
    monkeypatch.setenv("MODELO_ACTIVO", "real")
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")

    assert elegir_modelo().nombre == "respaldo"


def test_permitir_el_respaldo_no_afecta_si_no_se_pide_el_real(monkeypatch):
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")

    assert elegir_modelo().nombre == "simulado"


def test_con_clave_atiende_el_real_sin_construir_el_chat_antes(monkeypatch):
    """Elegir no llama a Gemini: el chat se construye la primera vez que genera."""
    monkeypatch.setenv("MODELO_ACTIVO", "real")
    monkeypatch.setenv("GEMINI_API_KEY", "clave-de-prueba")

    modelo = elegir_modelo()

    assert modelo.nombre == "real"
    assert modelo._chat is None


def test_con_la_cuota_agotada_el_real_no_esta_disponible(monkeypatch):
    """La clave está, pero el proveedor no responde: es la pieza incompleta."""
    monkeypatch.setenv("MODELO_ACTIVO", "real")
    monkeypatch.setenv("GEMINI_API_KEY", "clave-de-prueba")
    monkeypatch.setenv("MODELO_CAIDO", "1")

    with pytest.raises(ModeloNoDisponible) as error:
        elegir_modelo()

    assert "proveedor" in str(error.value)
    assert "clave-de-prueba" not in str(error.value)


def test_con_la_cuota_agotada_y_permiso_atiende_el_respaldo(monkeypatch):
    monkeypatch.setenv("MODELO_ACTIVO", "real")
    monkeypatch.setenv("GEMINI_API_KEY", "clave-de-prueba")
    monkeypatch.setenv("MODELO_CAIDO", "1")
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")

    assert elegir_modelo().nombre == "respaldo"


# --- Contrato: la misma prueba para cada implementación ---


def implementaciones():
    return [
        pytest.param(ModeloSimulado, id="simulado"),
        pytest.param(ModeloRespaldo, id="respaldo"),
        pytest.param(ModeloReal, id="real"),
    ]


@pytest.fixture
def modelo(request):
    clase = request.param
    if clase is ModeloReal:
        motivo = ModeloReal.motivo_no_disponible()
        if motivo:
            pytest.skip(f"modelo real no disponible: {motivo}")
    return clase()


@pytest.mark.parametrize("modelo", implementaciones(), indirect=True)
def test_contrato_devuelve_un_texto(modelo):
    assert isinstance(modelo.generar(PROMPT), str)


@pytest.mark.parametrize("modelo", implementaciones(), indirect=True)
def test_contrato_sin_contexto_dice_que_no_sabe(modelo):
    assert modelo.generar(VACIO) == SIN_INFORMACION


@pytest.mark.parametrize("modelo", implementaciones(), indirect=True)
def test_contrato_tiene_un_nombre_que_se_puede_mostrar(modelo):
    assert modelo.nombre in {"simulado", "respaldo", "real"}


# --- Lo que ve el cliente ---


@pytest.fixture
def cliente():
    return TestClient(app, raise_server_exceptions=False)


def test_salud_dice_que_modelo_atiende(cliente):
    respuesta = cliente.get("/salud")

    assert respuesta.status_code == 200
    assert respuesta.json()["modelo_activo"] == "simulado"


def test_salud_marca_el_respaldo_cuando_atiende(cliente, monkeypatch):
    monkeypatch.setenv("MODELO_ACTIVO", "real")
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")

    datos = cliente.get("/salud").json()

    assert datos["estado"] == "ok"
    assert datos["modelo_activo"] == "respaldo"


def test_salud_falla_con_503_si_no_hay_modelo_ni_permiso(cliente, monkeypatch):
    monkeypatch.setenv("MODELO_ACTIVO", "real")

    respuesta = cliente.get("/salud")

    assert respuesta.status_code == 503
    datos = respuesta.json()
    assert datos["modelo_activo"] == "ninguno"
    assert "GEMINI_API_KEY" in datos["motivo"]


def test_consultar_sin_modelo_ni_permiso_responde_503_claro(cliente, monkeypatch):
    """No se inventa una respuesta: el contrato del error es estable."""
    monkeypatch.setenv("MODELO_ACTIVO", "real")

    respuesta = cliente.post("/consulta", json={"pregunta": PREGUNTA})

    assert respuesta.status_code == 503
    datos = respuesta.json()
    assert datos["codigo"] == "modelo_no_disponible"
    assert "GEMINI_API_KEY" in datos["mensaje"]
