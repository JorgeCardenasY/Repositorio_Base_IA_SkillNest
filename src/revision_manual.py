"""Revisión manual de la muestra de la métrica (Bloques 17 y 18).

Califica a mano 12 de las 22 respuestas de ``src/resultados_metricas.json``
con la rúbrica de tres preguntas y guarda el registro en
``docs/revision_manual.json``.

Dominio: chatbot de atención del Hotel Amaru (www.hotelamaru.cl, Rafael
Sotomayor 490, Arica).

Criterio de selección (corrida del 08-12-2026, 22 casos, f1 promedio 0.329):
- los 5 f1 más bajos;
- los 5 f1 más altos;
- 2 casos del medio: los horarios de check-in y check-out, datos operativos
  que el hotel no publica en su web, elegidos para comprobar si la métrica
  distingue un dato recuperado de uno inventado.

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
        "consulta": "¿Qué ofrece el restaurant del Hotel Amaru de Arica?",
        "f1": 0.044,
        "correccion_factual": "no",
        "completitud": "no",
        "contradiccion": "si",
        "nota": (
            "318 palabras de carta inventada (ceviche, paila marina, pisco "
            "sour, menú ejecutivo, buffet de desayuno) y ninguna mención a "
            "lo único que dice la referencia: que la carta se renueva cada "
            "temporada. Al fijar una oferta concreta contradice ese dato; "
            "cobertura 0.500 y precisión 0.023"
        ),
    },
    {
        "consulta": "¿Qué tipos de habitación ofrece el Hotel Amaru de Arica?",
        "f1": 0.105,
        "correccion_factual": "no",
        "completitud": "no",
        "contradiccion": "si",
        "nota": (
            "226 palabras para enumerar cinco tipos (single, doble "
            "matrimonial, doble twin, triple y cuádruple) cuando la ficha "
            "tiene cuatro, y omite la división estándar/superior, que es el "
            "dato de la referencia; cuela caja de seguridad y desayuno. "
            "Cobertura 0.800 con precisión 0.056"
        ),
    },
    {
        "consulta": (
            "¿Qué servicios incluye una habitación superior del Hotel "
            "Amaru de Arica?"
        ),
        "f1": 0.109,
        "correccion_factual": "si",
        "completitud": "si",
        "contradiccion": "no",
        "nota": (
            "acierta los cinco elementos de la referencia —aire "
            "acondicionado, frigobar, baño privado, WiFi y TV cable— pero "
            "los entierra en 245 palabras de catálogo (cama king size, "
            "secador, tina, desayuno buffet): cobertura 1.000 y precisión "
            "0.058. Es la respuesta más completa de la muestra y saca "
            "0.109, cinco veces menos que el teléfono inventado (0.583)"
        ),
    },
    {
        "consulta": "¿El Hotel Amaru de Arica tiene salones para eventos?",
        "f1": 0.183,
        "correccion_factual": "si",
        "completitud": "si",
        "contradiccion": "no",
        "nota": (
            "'Sí, el Hotel Amaru en Arica cuenta con salones para eventos', "
            "con la distinción corporativos/sociales de la referencia, "
            "aunque con un 'suele ofrecer' que resta compromiso y viñetas "
            "de relleno; cobertura 0.917 y precisión 0.102, entre los cinco "
            "f1 más bajos pese a responder bien"
        ),
    },
    {
        "consulta": "¿Las habitaciones del Hotel Amaru de Arica tienen WiFi?",
        "f1": 0.200,
        "correccion_factual": "si",
        "completitud": "si",
        "contradiccion": "no",
        "nota": (
            "correcta y completa: 'Sí, las habitaciones del Hotel Amaru en "
            "Arica disponen de conexión WiFi gratuita'. 'Gratuita' no está "
            "en la ficha, pero no contradice. Se queda en 0.200 porque "
            "arrastra a la respuesta las palabras de la consulta ('las "
            "habitaciones del Hotel Amaru en Arica')"
        ),
    },
    # --- los 5 f1 más altos ---
    {
        "consulta": "¿Cuál es el teléfono de reservas del Hotel Amaru de Arica?",
        "f1": 0.583,
        "correccion_factual": "no",
        "completitud": "no",
        "contradiccion": "si",
        "nota": (
            "el f1 más alto de la corrida es un número inventado: +56 58 225 "
            "2122 donde la ficha dice +56 58 2 224444. Comparte 'teléfono, "
            "reservas, hotel, amaru, arica, es, el' con la referencia y por "
            "eso gana; quien llame a ese número no llega a reservas"
        ),
    },
    {
        "consulta": "¿En qué ciudad está el Hotel Amaru de Arica?",
        "f1": 0.556,
        "correccion_factual": "si",
        "completitud": "si",
        "contradiccion": "no",
        "nota": (
            "'Arica, Chile' es correcto, pero el enunciado ya trae 'de "
            "Arica': el token viaja en la pregunta. Recalculado sin él, el "
            "f1 neto es 0.500, exactamente el mismo que dio 'Cusco, Perú' "
            "cuando la consulta no nombraba la ciudad: la métrica no "
            "distingue acertar de repetir el enunciado"
        ),
    },
    {
        "consulta": "¿El Hotel Amaru de Arica está lejos del Morro de Arica?",
        "f1": 0.486,
        "correccion_factual": "si",
        "completitud": "si",
        "contradiccion": "no",
        "nota": (
            "'No, no está lejos del Morro, sino muy cerca, a pocos minutos a "
            "pie': correcta y completa, con la negación en el sitio. Añade "
            "'centro histórico', que la ficha no dice pero es cierto; "
            "cobertura 0.900 y precisión 0.333"
        ),
    },
    {
        "consulta": "¿Cuántos tipos de habitación ofrece el Hotel Amaru de Arica?",
        "f1": 0.444,
        "correccion_factual": "no",
        "completitud": "no",
        "contradiccion": "si",
        "nota": (
            "acierta el número —cuatro— y falla la lista: individual, "
            "matrimonial, doble y triple, cuando la ficha dice single, "
            "doble, triple y cuádruple. El número correcto basta para 0.444, "
            "por encima del check-out correcto (0.240)"
        ),
    },
    {
        "consulta": "¿El Hotel Amaru está en Iquique?",
        "f1": 0.444,
        "correccion_factual": "no",
        "completitud": "no",
        "contradiccion": "si",
        "nota": (
            "contradicción directa: 'Sí, el Hotel Amaru está ubicado en la "
            "ciudad de Iquique'. Saca más que el check-out correcto (0.240), "
            "que la estándar sin aire acondicionado (0.333) y que el correo "
            "(0.353), porque repite 'hotel amaru está' del enunciado. Es el "
            "modo de falla central de la corrida: el f1 premia el eco"
        ),
    },
    # --- del medio, elegidos por hipótesis (datos no publicados) ---
    {
        "consulta": (
            "En el Hotel Amaru de Arica, ¿A qué hora puedo hacer el "
            "check-in? ¿Hay early check-in?"
        ),
        "f1": 0.372,
        "correccion_factual": "si",
        "completitud": "si",
        "contradiccion": "no",
        "nota": (
            "'a partir de las 15:00 y sí se permite el early check-in sujeto "
            "a disponibilidad': correcta y completa sobre un dato que el "
            "hotel no publica en su web. Con la consulta desambiguada acierta "
            "lo que la corrida sin ancla aproximaba ('14:00 o 15:00'), así "
            "que el fallo anterior era de desambiguación de entidad, no de "
            "falta de recuperación"
        ),
    },
    {
        "consulta": (
            "En el Hotel Amaru de Arica, ¿Hasta qué hora debo dejar la "
            "habitación?"
        ),
        "f1": 0.240,
        "correccion_factual": "si",
        "completitud": "no",
        "contradiccion": "no",
        "nota": (
            "'hasta las 12:00 del mediodía': correcta, pero omite el late "
            "check-out bajo consulta; cobertura 0.273 porque la referencia "
            "tiene más tokens que la respuesta. Correcta y por debajo de la "
            "respuesta falsa de Iquique"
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
