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
def test_generar_devuelve_texto_con_los_dos_formatos_de_modelo(modelo):
    """Contrato: la respuesta es una cadena, venga de ``generar`` o de ``invoke``."""
    texto = generar(PROMPT, modelo=modelo)

    assert isinstance(texto, str)
    assert texto == CHECKIN
