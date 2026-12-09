"""Pruebas parciales de ``generar`` (nivel 1).

Comportamiento: el modelo simulado responde con el contexto y admite cuando no
hay contexto. Caso límite: acepta un doble con ``generar`` y un chat real con
``invoke``. Contrato: lo que devuelve es siempre un texto.
"""

import pytest

from servicio.cadena import SIN_INFORMACION, ModeloSimulado, construir_prompt, generar
from tests.parciales.conftest import CHECKIN, CHECKIN_FUENTE

PREGUNTA = "¿A qué hora puedo hacer el check-in?"

PROMPT = construir_prompt(PREGUNTA, [{"fuente": CHECKIN_FUENTE, "texto": CHECKIN}])


def test_el_modelo_simulado_responde_con_el_contexto():
    assert ModeloSimulado().generar(PROMPT) == CHECKIN


def test_el_modelo_simulado_admite_cuando_no_hay_contexto():
    prompt_vacio = construir_prompt(PREGUNTA, [])

    assert ModeloSimulado().generar(prompt_vacio) == SIN_INFORMACION


def test_el_modelo_simulado_no_devuelve_la_etiqueta_de_la_cita():
    """Con título y sección en la cita, la respuesta sigue siendo el fragmento."""
    prompt = construir_prompt(
        PREGUNTA,
        [{
            "fuente": CHECKIN_FUENTE,
            "texto": CHECKIN,
            "titulo": "Horarios",
            "seccion": "Check-in y check-out",
        }],
    )

    respuesta = ModeloSimulado().generar(prompt)

    assert respuesta == CHECKIN
    assert CHECKIN_FUENTE not in respuesta


class Bloque:
    """Objeto con la forma de una respuesta de LangChain."""

    def __init__(self, content):
        self.content = content


class ChatPorBloques:
    """Chat doble que devuelve el contenido en bloques, como Gemini."""

    def invoke(self, prompt):
        return Bloque([{"type": "text", "text": CHECKIN}])


class DobleConGenerar:
    """Doble con el método ``generar`` que usan los componentes."""

    def generar(self, prompt):
        return CHECKIN


@pytest.mark.parametrize("modelo", [DobleConGenerar(), ChatPorBloques()])
def test_contrato_la_respuesta_del_modelo_es_texto(modelo):
    """Contrato: la respuesta es una cadena, venga de ``generar`` o de ``invoke``."""
    texto = generar(PROMPT, modelo=modelo)

    assert isinstance(texto, str)
    assert texto == CHECKIN


def test_sin_modelo_se_usa_el_simulado(monkeypatch):
    """``generar`` sin modelo nunca llama a Gemini: usa el doble."""
    monkeypatch.delenv("MODELO_ACTIVO", raising=False)

    assert generar(PROMPT) == CHECKIN


def test_el_modelo_simulado_salta_los_encabezados_del_contexto():
    """El encabezado del documento no es una respuesta: el dato está debajo."""
    prompt = construir_prompt(
        PREGUNTA,
        [
            {
                "fuente": CHECKIN_FUENTE,
                "texto": "# Horarios de check-in\n\nEl check-in es desde las 15:00.",
            }
        ],
    )

    assert ModeloSimulado().generar(prompt) == "El check-in es desde las 15:00."


def test_con_la_instruccion_de_todo_el_contexto_junta_las_partes():
    """Si el prompt pide todo el contexto, el doble une los dos bloques."""
    prompt = construir_prompt(
        PREGUNTA,
        [
            {"fuente": CHECKIN_FUENTE, "texto": CHECKIN},
            {"fuente": "02_ubicacion_contacto.md", "texto": "El teléfono es 224444."},
        ],
    )

    texto = ModeloSimulado().generar(prompt)

    assert CHECKIN in texto
    assert "224444" in texto
