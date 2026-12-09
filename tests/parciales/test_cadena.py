"""Pruebas de par y de cadena (niveles 2 y 3).

Nivel 2: la salida de ``recuperar`` entra en ``construir_prompt`` y lo que el
modelo recibe contiene el contexto recuperado. Nivel 3: los cuatro componentes
juntos, con el modelo simulado. Se escriben después de que los niveles 1 pasan.
"""

from servicio.cadena import ModeloSimulado, construir_prompt, ejecutar, recuperar
from tests.parciales.conftest import (
    CHECKIN,
    CHECKIN_FUENTE,
    CONTACTO,
    CONTACTO_FUENTE,
    LEJANO_FUENTE,
    DISTANCIA_CERCANA,
    DISTANCIA_LEJANA,
    DISTANCIA_MEDIA,
    StoreFijo,
    documento,
)

PREGUNTA = "¿A qué hora puedo hacer el check-in?"


class ModeloEspia:
    """Guarda el prompt que recibe y devuelve una respuesta fija."""

    def __init__(self):
        self.prompts = []

    def generar(self, prompt):
        self.prompts.append(prompt)
        return "respuesta fija"


def test_recuperar_y_construir_prompt_se_entienden():
    """Nivel 2: el contrato entre los dos primeros componentes."""
    prompt = construir_prompt(PREGUNTA, recuperar(PREGUNTA, store=StoreFijo()))

    assert CHECKIN in prompt


def test_el_modelo_recibe_el_contexto_recuperado():
    espia = ModeloEspia()

    ejecutar(PREGUNTA, modelo=espia, store=StoreFijo())

    assert len(espia.prompts) == 1
    assert CHECKIN in espia.prompts[0]


def test_cadena_completa_con_el_modelo_simulado():
    """Nivel 3: los cuatro componentes, sin red y sin clave.

    El modelo se inyecta siempre: sin ``modelo=`` la cadena usa el real y la
    prueba dejaría de ser parcial (red, clave y cuota en cada ejecución).
    """
    texto, fuentes = ejecutar(
        PREGUNTA,
        modelo=ModeloSimulado(),
        store=StoreFijo(pares=[(documento(CHECKIN, CHECKIN_FUENTE), 0.42)]),
    )

    assert texto == CHECKIN
    assert fuentes == [CHECKIN_FUENTE]


def test_sin_contexto_la_cadena_no_llama_al_modelo():
    """El umbral corta antes de generar: no se gasta cuota ni se inventa."""
    espia = ModeloEspia()
    store = StoreFijo(pares=[(documento("Habitaciones.", LEJANO_FUENTE), DISTANCIA_LEJANA)])

    texto, fuentes = ejecutar("¿Venden gift cards?", modelo=espia, store=store)

    assert espia.prompts == []
    assert fuentes == []
    assert "No encuentro esa informacion" in texto



def test_una_pregunta_compuesta_recibe_las_dos_partes():
    """Nivel 3 con dos fuentes: la respuesta no puede quedarse con una sola."""
    store = StoreFijo(
        pares=[
            (documento(CHECKIN, CHECKIN_FUENTE), DISTANCIA_CERCANA),
            (documento(CONTACTO, CONTACTO_FUENTE), DISTANCIA_MEDIA),
        ]
    )

    texto, fuentes = ejecutar(
        "¿A qué hora es el check-in y cuál es el teléfono de reservas?",
        modelo=ModeloSimulado(),
        store=store,
    )

    assert CHECKIN in texto
    assert CONTACTO in texto
    # ``empaquetar`` devuelve las fuentes ordenadas, no en orden de aparición.
    assert fuentes == [CONTACTO_FUENTE, CHECKIN_FUENTE]
