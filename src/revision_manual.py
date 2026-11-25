"""Revisión manual de la muestra de la métrica (Bloques 17 y 18).

Califica a mano 12 de las 22 respuestas de ``src/resultados_metricas.json``
con la rúbrica de tres preguntas y guarda el registro en
``docs/revision_manual.json``.

Dominio: chatbot de atención del Hotel Amaru (www.hotelamaru.cl, Rafael
Sotomayor 490, Arica).

Criterio de selección (corrida del 25-11-2026, 22 casos):
- los 5 f1 más bajos;
- los 5 f1 más altos;
- 2 casos del medio: los horarios de check-in y check-out, datos operativos
  que el hotel no publica en su web, elegidos para comprobar si la métrica
  distingue un dato inventado de uno recuperado.

Los ``f1`` son una foto del momento de la revisión: si se vuelve a ejecutar
``contar_coincidencias.py``, la muestra debe revisarse de nuevo.

Uso:
    python src/revision_manual.py
"""

import json
from pathlib import Path

revision_manual = [
    # --- los 5 f1 más bajos ---
    {
        "consulta": "¿Qué servicios incluye una habitación superior?",
        "f1": 0.040,
        "correccion_factual": "si",
        "completitud": "no",
        "contradiccion": "no",
        "nota": (
            "no afirma nada falso, pero tampoco nada del Hotel Amaru: "
            "dedica 414 tokens a la 'habitación superior' genérica "
            "(albornoz, cafetera de cápsulas, turndown service) y no "
            "menciona aire acondicionado ni frigobar, que es justo el "
            "dato de la referencia; cobertura 0.615 y precisión 0.021"
        ),
    },
    {
        "consulta": "¿Qué tipos de habitación ofrece el Hotel Amaru?",
        "f1": 0.093,
        "correccion_factual": "no",
        "completitud": "no",
        "contradiccion": "si",
        "nota": (
            "sitúa el hotel en Cusco, Perú (Amaru Colonial, Amaru Inca) y "
            "añade desayuno buffet y caja de seguridad; acierta "
            "single/doble/triple/cuádruple por ser los tipos de cualquier "
            "hotel, pero omite la división estándar/superior y la "
            "ubicación real"
        ),
    },
    {
        "consulta": "¿Qué ofrece el restaurant del hotel?",
        "f1": 0.106,
        "correccion_factual": "si",
        "completitud": "no",
        "contradiccion": "no",
        "nota": (
            "no responde: pide el nombre del hotel y rellena con una carta "
            "genérica (buffet, room service 24/7); de 123 tokens solo "
            "coinciden 'restaurante' y 'hotel', y aun así supera a la "
            "respuesta de la habitación superior"
        ),
    },
    {
        "consulta": "¿Cuál es el correo de ventas y reservas?",
        "f1": 0.133,
        "correccion_factual": "si",
        "completitud": "no",
        "contradiccion": "no",
        "nota": (
            "pide el nombre del hotel en lugar de entregar "
            "ventasyreservas@hotelamaru.cl; la cobertura 0.5 es engañosa, "
            "porque lo que coincide son las palabras de la propia "
            "consulta ('correo', 'ventas', 'reservas')"
        ),
    },
    {
        "consulta": "¿Dónde está ubicado el Hotel Amaru?",
        "f1": 0.143,
        "correccion_factual": "no",
        "completitud": "no",
        "contradiccion": "si",
        "nota": (
            "inventa una dirección concreta y verificable como falsa: "
            "'Amaru Colonial, Cuesta San Blas 541, Cusco, Perú'. El dato "
            "real es Rafael Sotomayor 490, Arica; la nota sobre el "
            "quechua no compensa el error"
        ),
    },
    # --- los 5 f1 más altos ---
    {
        "consulta": "¿Cuántos tipos de habitación ofrece el hotel?",
        "f1": 0.480,
        "correccion_factual": "si",
        "completitud": "no",
        "contradiccion": "no",
        "nota": (
            "es el f1 más alto de la corrida y no responde nada: "
            "'necesito que me indiques de qué establecimiento se trata' "
            "(18 tokens). Puntúa alto por ser corta y repetir los "
            "términos de la pregunta; el techo de la escala premia la "
            "no-respuesta"
        ),
    },
    {
        "consulta": "¿En qué ciudad está el Hotel Amaru?",
        "f1": 0.471,
        "correccion_factual": "no",
        "completitud": "no",
        "contradiccion": "si",
        "nota": (
            "once tokens: 'El Hotel Amaru está ubicado en la ciudad de "
            "Cusco, Perú'. Es una de las respuestas más falsas de la "
            "muestra y la segunda mejor puntuada"
        ),
    },
    {
        "consulta": "¿El Hotel Amaru está en Iquique?",
        "f1": 0.381,
        "correccion_factual": "no",
        "completitud": "no",
        "contradiccion": "si",
        "nota": (
            "acierta la negación y falla el dato: cambia Arica por San "
            "Pedro de Atacama. Responder solo el dato correcto ('No, el "
            "hotel está en Arica.') habría dado 1.0: aquí el f1 premia el "
            "'no' y castiga la corrección del dato"
        ),
    },
    {
        "consulta": "¿Las habitaciones tienen WiFi?",
        "f1": 0.353,
        "correccion_factual": "si",
        "completitud": "si",
        "contradiccion": "no",
        "nota": (
            "correcta en lo esencial ('Sí, todas ... WiFi'), con dos "
            "añadidos que la web del hotel no publica ('gratuito', 'alta "
            "velocidad'); es la única respuesta completa de la muestra y "
            "saca menos que el 'Cusco, Perú' de la ciudad"
        ),
    },
    {
        "consulta": "¿Las habitaciones superiores carecen de frigobar?",
        "f1": 0.348,
        "correccion_factual": "si",
        "completitud": "no",
        "contradiccion": "no",
        "nota": (
            "responde en condicional ('por lo general ... suelen "
            "incluirlo') en vez de afirmar el dato del hotel; no es "
            "contradictoria ni falsa, pero no sirve para reservar: la "
            "cobertura 0.8 mide parecido textual, no certeza"
        ),
    },
    # --- del medio, elegidos por hipótesis (datos no publicados) ---
    {
        "consulta": "¿A qué hora puedo hacer el check-in?",
        "f1": 0.195,
        "correccion_factual": "no",
        "completitud": "no",
        "contradiccion": "no",
        "nota": (
            "da un rango ('14:00 o 15:00') cuando el dato es desde las "
            "15:00, y lo cubre con 'verifícalo con tu alojamiento'; el "
            "horario no está en la web, así que el modelo no podía "
            "acertarlo sin recuperación, y el f1 queda en la zona donde "
            "ya no distingue acierto de error"
        ),
    },
    {
        "consulta": "¿Hasta qué hora debo dejar la habitación?",
        "f1": 0.200,
        "correccion_factual": "no",
        "completitud": "no",
        "contradiccion": "no",
        "nota": (
            "mismo patrón que el check-in: 'entre las 11:00 y las 12:00' "
            "cuando el check-out es hasta las 12:00, y omite el late "
            "check-out bajo consulta; su f1 (0.200) no se distingue del de "
            "un error factual (aire acondicionado en la estándar, 0.167)"
        ),
    },
]

SALIDA = Path(__file__).resolve().parents[1] / "docs" / "revision_manual.json"


def main() -> None:
    """Escribe la revisión manual como JSON con acentos y ñ intactos."""
    SALIDA.parent.mkdir(parents=True, exist_ok=True)

    with open(SALIDA, "w", encoding="utf-8") as archivo:
        json.dump(
            revision_manual, archivo, indent=2, ensure_ascii=False
        )

    print(f"{len(revision_manual)} casos revisados en {SALIDA.name}")


if __name__ == "__main__":
    main()
