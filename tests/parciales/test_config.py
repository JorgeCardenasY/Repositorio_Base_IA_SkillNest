"""Pruebas parciales de la configuración (U3.4-03).

La configuración decide el entorno y si hay clave. Cada prueba fija las
variables que necesita con ``monkeypatch`` y las deshace al terminar: una prueba
parcial nunca lee el entorno real, porque entonces pasaría en tu equipo y
fallaría en el de tu compañero.

Los valores son falsos y el mensaje de error se comprueba sin revelar la clave,
que es la misma regla de no filtrar secretos de las unidades anteriores.
"""

import pytest

from servicio import config


def test_entorno_por_omision_es_desarrollo(monkeypatch):
    monkeypatch.delenv("ENTORNO", raising=False)

    assert config.entorno() == "desarrollo"


def test_entorno_toma_el_valor_de_la_variable(monkeypatch):
    monkeypatch.setenv("ENTORNO", "produccion")

    assert config.entorno() == "produccion"


def test_sin_clave_el_modelo_no_esta_configurado(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    assert config.modelo_configurado() is False


def test_con_clave_el_modelo_esta_configurado(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "clave-de-prueba")

    assert config.modelo_configurado() is True


def test_clave_vacia_cuenta_como_ausente(monkeypatch):
    """El caso que aparece en la práctica: la variable existe y está en blanco."""
    monkeypatch.setenv("GEMINI_API_KEY", "")

    assert config.modelo_configurado() is False


def test_sin_clave_pedirla_falla_nombrando_la_variable(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    with pytest.raises(config.ConfiguracionIncompleta) as error:
        config.clave_modelo()

    assert "GEMINI_API_KEY" in str(error.value)


def test_contrato_la_clave_es_un_texto_y_no_se_filtra_al_error(monkeypatch):
    """La clave sale como texto y nunca aparece en el mensaje de error."""
    monkeypatch.setenv("GEMINI_API_KEY", "clave-de-prueba")
    assert isinstance(config.clave_modelo(), str)

    monkeypatch.delenv("GEMINI_API_KEY")
    with pytest.raises(config.ConfiguracionIncompleta) as error:
        config.clave_modelo()

    assert "clave-de-prueba" not in str(error.value)


def test_por_omision_se_pide_el_modelo_simulado(monkeypatch):
    """Sin variable, la cadena atiende con el doble: no gasta cuota."""
    monkeypatch.delenv("MODELO_ACTIVO", raising=False)

    assert config.modelo_pedido() == "simulado"


def test_se_puede_pedir_el_modelo_real(monkeypatch):
    monkeypatch.setenv("MODELO_ACTIVO", "real")

    assert config.modelo_pedido() == "real"


def test_el_respaldo_esta_apagado_por_omision(monkeypatch):
    """Un respaldo que se activa solo convierte un fallo visible en una mentira."""
    monkeypatch.delenv("PERMITIR_RESPALDO", raising=False)

    assert config.respaldo_permitido() is False


def test_el_respaldo_se_activa_solo_con_uno(monkeypatch):
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    assert config.respaldo_permitido() is True

    monkeypatch.setenv("PERMITIR_RESPALDO", "si")
    assert config.respaldo_permitido() is False
