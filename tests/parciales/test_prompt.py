"""Pruebas parciales de ``construir_prompt`` (nivel 1).

Comportamiento: la pregunta y el contexto llegan al prompt, con un fragmento
por bloque. Caso límite: sin fragmentos el prompt sigue siendo un texto y el
caso vacío lo resuelve ``ejecutar``. Contrato: el prompt es una cadena y pide
citar y admitir cuando el contexto no alcanza.
"""

from servicio.cadena import construir_prompt
from tests.parciales.conftest import (
    CHECKIN,
    CHECKIN_FUENTE,
    REINTENTOS,
    REINTENTOS_FUENTE,
)

PREGUNTA = "¿A qué hora puedo hacer el check-in?"

FRAGMENTOS = [
    {"fuente": CHECKIN_FUENTE, "texto": CHECKIN},
    {"fuente": REINTENTOS_FUENTE, "texto": REINTENTOS},
]


def test_el_prompt_incluye_la_pregunta_y_el_contexto():
    prompt = construir_prompt(PREGUNTA, FRAGMENTOS[:1])

    assert PREGUNTA in prompt
    assert CHECKIN in prompt


def test_varios_fragmentos_van_uno_por_bloque_numerado():
    prompt = construir_prompt(PREGUNTA, FRAGMENTOS)

    assert f"[1] {CHECKIN}" in prompt
    assert f"[2] {REINTENTOS}" in prompt


def test_sin_fragmentos_el_prompt_sigue_siendo_un_texto():
    prompt = construir_prompt(PREGUNTA, [])

    assert isinstance(prompt, str)
    assert PREGUNTA in prompt
    assert "Contexto:" in prompt


def test_contrato_el_prompt_pide_citar_y_admitir_cuando_no_alcanza():
    prompt = construir_prompt(PREGUNTA, FRAGMENTOS)

    assert isinstance(prompt, str)
    assert "todo el contexto" in prompt
    assert "Cita la" in prompt
    assert "dilo explicitamente" in prompt
