"""Conteo de coincidencias y métricas de precisión, cobertura y F1.

Evalúa las respuestas del chatbot de atención del Hotel Amaru
(www.hotelamaru.cl, Rafael Sotomayor 490, Arica) comparando los tokens de una
referencia con los de la respuesta del modelo. ``calcular_metricas`` procesa
ambos textos y devuelve las tres métricas.

Uso:
    python src/contar_coincidencias.py

El bloque ``__main__`` consulta al modelo una vez por caso del dataset de
evaluación, calcula sus métricas y guarda el resultado en
``src/resultados_metricas.json`` (una escritura por caso, para no perder la
corrida si el proveedor corta por cuota). Importar este módulo no consulta al
modelo ni escribe archivos.

Procedencia de las referencias: habitaciones, servicios, dirección, teléfono y
correo provienen del sitio oficial del hotel. Los horarios de check-in (desde
las 15:00) y check-out (hasta las 12:00), con early y late check-in/check-out
bajo consulta, son datos operativos que el hotel no publica en la web: el
modelo no puede conocerlos sin recuperación, y por eso el dataset los incluye a
propósito.
"""

import json
import time
from collections import Counter
from pathlib import Path

from cliente import consultar_modelo
from pipeline import procesar_texto

SALIDA = Path(__file__).with_name("resultados_metricas.json")
PAUSA_SEGUNDOS = 3
BREVE = "Responde en una sola frase, sin listas ni markdown."


def contar_coincidencias(
    tokens_referencia: list[str],
    tokens_respuesta: list[str],
) -> int:
    """Cuenta los tokens comunes respetando las repeticiones."""
    return sum(
        (Counter(tokens_referencia) & Counter(tokens_respuesta)).values()
    )


def calcular_precision_cobertura_f1(
    tokens_referencia: list[str],
    tokens_respuesta: list[str],
) -> dict[str, float]:
    """Calcula precisión, cobertura y F1 de dos listas de tokens."""
    if not tokens_respuesta or not tokens_referencia:
        return {"precision": 0.0, "cobertura": 0.0, "f1": 0.0}

    coincidencias = contar_coincidencias(
        tokens_referencia, tokens_respuesta
    )

    precision = coincidencias / len(tokens_respuesta)
    cobertura = coincidencias / len(tokens_referencia)

    if precision + cobertura == 0:
        f1 = 0.0
    else:
        f1 = 2 * precision * cobertura / (precision + cobertura)

    return {
        "precision": precision,
        "cobertura": cobertura,
        "f1": f1,
    }


def calcular_metricas(
    texto_referencia: str,
    texto_respuesta: str,
) -> dict[str, float]:
    """Procesa ambos textos y devuelve precisión, cobertura y F1."""
    tokens_referencia = procesar_texto(texto_referencia)
    tokens_respuesta = procesar_texto(texto_respuesta)
    return calcular_precision_cobertura_f1(
        tokens_referencia, tokens_respuesta
    )


# Dataset de evaluación: (consulta, referencia[, system_instruction]).
# Dominio: chatbot de atención del Hotel Amaru (Arica). Los casos sin
# instrucción producen respuestas largas y los marcados con BREVE, respuestas
# de una sola frase. Ese contraste es el que se revisa a mano en
# docs/limites_metrica.md.
casos: list[tuple] = [
    # --- respuestas largas, sin instrucción ---
    (
        "¿Qué tipos de habitación ofrece el Hotel Amaru de Arica?",
        "El Hotel Amaru ofrece habitaciones single, doble, triple y cuádruple, "
        "en versión estándar y superior.",
    ),
    (
        "¿Dónde está ubicado el Hotel Amaru de Arica?",
        "El Hotel Amaru está en Rafael Sotomayor 490, en el centro de Arica, "
        "a pasos del Morro.",
    ),
    (
        "¿Qué servicios incluye una habitación superior del Hotel Amaru de Arica?",
        "La habitación superior incluye aire acondicionado, frigobar, baño "
        "privado, WiFi y TV cable.",
    ),
    (
        "¿El Hotel Amaru de Arica tiene salones para eventos?",
        "Sí, el Hotel Amaru tiene salones equipados para eventos sociales y "
        "corporativos.",
    ),
    (
        "¿Qué ofrece el restaurant del Hotel Amaru de Arica?",
        "El restaurant del hotel renueva su carta cada temporada según los "
        "ingredientes de estación.",
    ),
    # --- respuestas de una frase (instrucción de brevedad) ---
    (
        "¿Qué diferencia hay entre una habitación estándar y una superior del Hotel Amaru de Arica?",
        "La superior tiene aire acondicionado y frigobar; la estándar, "
        "ventilador.",
        BREVE,
    ),
    (
        "¿Qué incluye una habitación estándar del Hotel Amaru de Arica?",
        "La estándar incluye ventilador, baño privado, WiFi, TV cable y "
        "estacionamiento.",
        BREVE,
    ),
    ("¿Las habitaciones del Hotel Amaru de Arica tienen WiFi?", "Sí, todas incluyen WiFi.", BREVE),
    (
        "¿Las habitaciones estándar del Hotel Amaru de Arica incluyen estacionamiento?",
        "Sí, las estándar incluyen estacionamiento.",
        BREVE,
    ),
    (
        "¿Qué atractivo turístico está cerca del Hotel Amaru de Arica?",
        "El Morro de Arica está a pasos del hotel.",
        BREVE,
    ),
    (
        "¿Cuántos tipos de habitación ofrece el Hotel Amaru de Arica?",
        "El hotel ofrece cuatro tipos de habitación.",
        BREVE,
    ),
    (
        "¿El Hotel Amaru de Arica tiene restaurant?",
        "Sí, el hotel tiene restaurant con carta de temporada.",
        BREVE,
    ),
    # --- datos verificables: dirección, contacto y horarios ---
    (
        "¿En qué dirección está el Hotel Amaru de Arica?",
        "El Hotel Amaru está en Rafael Sotomayor 490, Arica.",
        BREVE,
    ),
    (
        "¿En qué ciudad está el Hotel Amaru de Arica?",
        "El hotel está en Arica, Chile.",
        BREVE,
    ),
    (
        "¿Cuál es el teléfono de reservas del Hotel Amaru de Arica?",
        "El teléfono de reservas es +56 58 2 224444.",
        BREVE,
    ),
    (
        "¿Cuál es el correo de ventas y reservas del Hotel Amaru de Arica?",
        "El correo es ventasyreservas@hotelamaru.cl.",
        BREVE,
    ),
    (
        "En el Hotel Amaru de Arica, ¿A qué hora puedo hacer el check-in? ¿Hay early check-in?",
        "El check-in es desde las 15:00 y hay early check-in consultando.",
        BREVE,
    ),
    (
        "En el Hotel Amaru de Arica, ¿Hasta qué hora debo dejar la habitación?",
        "El check-out es hasta las 12:00 y hay late check-out consultando.",
        BREVE,
    ),
    # --- respuestas de si/no con negación ---
    ("¿El Hotel Amaru está en Iquique?", "No, el hotel está en Arica.", BREVE),
    (
        "¿Las habitaciones estándar del Hotel Amaru de Arica tienen aire acondicionado?",
        "No, las estándar tienen ventilador.",
        BREVE,
    ),
    (
        "¿El Hotel Amaru de Arica está lejos del Morro de Arica?",
        "No, el hotel está a pasos del Morro de Arica.",
        BREVE,
    ),
    (
        "¿Las habitaciones superiores del Hotel Amaru de Arica carecen de frigobar?",
        "No, las superiores incluyen frigobar.",
        BREVE,
    ),
]


def generar_resultados(casos: list[tuple], salida: Path = SALIDA) -> list[dict]:
    """Consulta el modelo caso por caso y guarda el JSON tras cada respuesta."""
    resultados: list[dict] = []

    for consulta, referencia, *resto in casos:
        instruccion = resto[0] if resto else ""
        try:
            respuesta = consultar_modelo(consulta, instruccion)
        except (RuntimeError, ValueError) as error:
            print(f"{consulta} -> error: {error}")
            continue

        metricas = calcular_metricas(referencia, respuesta)
        resultados.append({
            "consulta": consulta,
            "respuesta": respuesta,
            **metricas,
        })

        with open(salida, "w", encoding="utf-8") as archivo:
            json.dump(resultados, archivo, indent=2, ensure_ascii=False)

        print(f"{consulta} -> f1={metricas['f1']:.3f}")
        time.sleep(PAUSA_SEGUNDOS)

    return resultados


def resumir_metricas(resultados: list[dict]) -> dict[str, float]:
    """Devuelve el promedio de cada métrica sobre los resultados dados."""
    if not resultados:
        return {
            "precision_promedio": 0,
            "cobertura_promedio": 0,
            "f1_promedio": 0,
        }

    n = len(resultados)

    return {
        "precision_promedio": sum(
            r["precision"] for r in resultados
        ) / n,
        "cobertura_promedio": sum(
            r["cobertura"] for r in resultados
        ) / n,
        "f1_promedio": sum(r["f1"] for r in resultados) / n,
    }


def main() -> None:
    """Genera las métricas de todo el dataset y guarda el JSON."""
    resultados = generar_resultados(casos)
    resumen = resumir_metricas(resultados)

    print(f"\n{len(resultados)} casos guardados en {SALIDA.name}")
    print(f"f1 promedio: {resumen['f1_promedio']:.3f}")

    peores_casos = sorted(resultados, key=lambda r: r["f1"])
    for caso in peores_casos[:3]:
        print(f"peor f1: {caso['consulta']} -> {caso['f1']:.3f}")

    if len(resultados) < 20:
        raise SystemExit(
            f"Se esperaban al menos 20 casos y se guardaron {len(resultados)}"
        )


if __name__ == "__main__":
    main()
