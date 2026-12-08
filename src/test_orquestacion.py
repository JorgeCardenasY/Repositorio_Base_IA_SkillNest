"""Verificación de extremo a extremo de la chain con enrutamiento.

CMID 15700 / U2.3-09: cubre el checklist completo del Bloque 20
(normalización, cada ruta incluida la por defecto, fallback que se
ejecuta y fallo fuera de cualquier ruta concreta).
"""

import os
from unittest.mock import MagicMock

# ``enrutamiento`` construye el modelo al importarse y el cliente exige una clave
# de Gemini, así que sin ``.env`` la suite no se puede ni recolectar. Estas
# pruebas sustituyen el modelo por dobles y no hacen llamadas, de modo que una
# clave de relleno alcanza para que el clon limpio se pueda probar.
os.environ.setdefault("GEMINI_API_KEY", "clave-de-prueba-sin-uso-real")
os.environ.setdefault("GOOGLE_API_KEY", "clave-de-prueba-sin-uso-real")

from langchain_core.runnables import RunnableLambda

from enrutamiento import (
    construir_bifurcacion,
    construir_cadena_con_enrutamiento,
    construir_cadena_queja_segura,
    construir_paso_clasificacion,
    procesar_mensaje_seguro,
)


def test_clasificacion_normaliza_espacios_y_mayusculas():
    modelo_falso = RunnableLambda(lambda _: "  QUEJA \n")
    paso = construir_paso_clasificacion(modelo_llm=modelo_falso)

    assert paso.invoke({"mensaje": "llevo dos días sin wifi"}) == "queja"


def test_cada_ruta_se_elige_segun_la_clasificacion():
    def ruta(etiqueta):
        return RunnableLambda(lambda payload: f"{etiqueta}:{payload['mensaje']}")

    bifurcacion = construir_bifurcacion(
        queja=ruta("queja"),
        sugerencia=ruta("sugerencia"),
        defecto=ruta("defecto"),
    )
    cadena = construir_cadena_con_enrutamiento(
        paso_clasificacion=RunnableLambda(lambda payload: payload["tipo"]),
        bifurcacion_rama=bifurcacion,
    )

    assert cadena.invoke({"tipo": "queja", "mensaje": "a"}) == "queja:a"
    assert cadena.invoke({"tipo": "sugerencia", "mensaje": "b"}) == "sugerencia:b"
    assert cadena.invoke({"tipo": "pregunta", "mensaje": "c"}) == "defecto:c"


def test_cadena_queja_usa_fallback_ante_fallo_del_modelo():
    def fallar_a_proposito(x):
        raise ConnectionError("simulado")

    cadena_queja_falsa = RunnableLambda(fallar_a_proposito)
    cadena_queja_segura = construir_cadena_queja_segura(cadena_queja_falsa)

    resultado = cadena_queja_segura.invoke({"mensaje": "esto no funciona"})

    assert "equipo" in resultado.lower()


def test_procesar_mensaje_seguro_no_propaga_excepciones():
    clasificacion_falsa = MagicMock()
    clasificacion_falsa.side_effect = ConnectionError("simulado")

    cadena_falsa = construir_cadena_con_enrutamiento(
        paso_clasificacion=clasificacion_falsa,
    )

    resultado = procesar_mensaje_seguro(cadena_falsa, "mensaje de prueba")

    assert "no pudimos procesar" in resultado.lower()
