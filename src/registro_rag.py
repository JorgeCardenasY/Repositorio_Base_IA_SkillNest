"""Instrumentación de latencia y costo del flujo RAG (U2.5-15, Bloque 28).

Mide una consulta completa —recuperación, armado del prompt y generación— con
tiempos por etapa y con los tokens reales que informa la API, y deja una línea
por corrida en ``registros_latencia_costo.jsonl`` (JSON Lines).

Decisiones que el módulo deja explícitas:

- **Costo con las tarifas del repositorio**: se reutiliza ``calcular_costo`` de
  ``consulta_y_consumo`` con ``PRECIO_ENTRADA_GEMINI`` y ``PRECIO_SALIDA_GEMINI``
  de ``comparativa_pricing_hotel``. No se inventa una tarifa nueva para esta
  actividad.
- **Un campo ``origen`` por línea**: ``"real"`` cuando la consulta golpeó la API
  y ``"simulado"`` cuando el objeto que genera la respuesta se inyectó desde una
  prueba. La lección advierte contra mezclar corridas descartables con reales sin
  distinguirlas; este campo es la distinción.
- **Tiempo por etapa, no cronómetro externo**: ``medir`` instrumenta cada tramo,
  porque un total sin desglose no dice dónde está el cuello de botella.

Uso:
    python src/registro_rag.py
"""

from __future__ import annotations

import json
import os
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

from comparativa_pricing_hotel import (
    PRECIO_ENTRADA_GEMINI,
    PRECIO_SALIDA_GEMINI,
)
from consulta_y_consumo import calcular_costo
from indexar_corpus import PERSIST
from recuperacion import construir_prompt

load_dotenv()

RAIZ = Path(__file__).resolve().parents[1]

REGISTRO = RAIZ / "registros_latencia_costo.jsonl"
MODELO = os.getenv("MODELO", "gemini-3.6-flash")
K_POR_DEFECTO = 3

# Cuatro consultas: la misma pregunta con k=3 y k=6 (para ver el efecto de k en
# los tokens de entrada) más dos preguntas de zonas distintas del corpus.
CONSULTAS = [
    ("¿A que hora es el check-in en el Hotel Amaru?", 3),
    ("¿A que hora es el check-in en el Hotel Amaru?", 6),
    ("¿Que pasa si la API responde con un error 429?", 3),
    ("¿Que diferencia hay entre la habitacion estandar y la superior?", 3),
]


@contextmanager
def medir(tiempos: dict, etapa: str):
    """Acumula en ``tiempos[etapa]`` los segundos que dura el bloque."""
    inicio = time.perf_counter()
    try:
        yield
    finally:
        tiempos[etapa] = time.perf_counter() - inicio


def costo_de(tokens: dict | None) -> float:
    """Costo en dólares a partir de los tokens de LangChain.

    Se traduce ``usage_metadata`` al formato que espera ``calcular_costo`` para
    no duplicar la fórmula ni las tarifas del repositorio.
    """
    if not tokens:
        return 0.0

    datos = {"usageMetadata": {
        "promptTokenCount": tokens.get("input_tokens", 0),
        "candidatesTokenCount": tokens.get("output_tokens", 0),
        "thoughtsTokenCount": tokens.get("thoughts_tokens", 0),
    }}
    return calcular_costo(datos, PRECIO_ENTRADA_GEMINI, PRECIO_SALIDA_GEMINI)


def modelo_de_chat(modelo: str = MODELO):
    """Cliente real de generación."""
    from langchain_google_genai import ChatGoogleGenerativeAI

    return ChatGoogleGenerativeAI(model=modelo)


def registrar_consulta(
    pregunta: str,
    persist: Path = PERSIST,
    k: int = K_POR_DEFECTO,
    store=None,
    generador=None,
    origen: str = "real",
    modelo: str = MODELO,
) -> dict:
    """Corre una consulta RAG y devuelve su registro medido.

    ``store`` y ``generador`` permiten inyectar el índice y el modelo; sin ellos
    se usan los reales. Quien inyecta debe marcar ``origen="simulado"``: el
    archivo tiene que distinguir una corrida medida de una de prueba.
    """
    if origen not in {"real", "simulado"}:
        raise ValueError("origen debe ser 'real' o 'simulado'")

    tiempos: dict[str, float] = {}
    with medir(tiempos, "embed_y_busqueda"):
        prompt, citas = construir_prompt(pregunta, persist=persist, k=k, store=store)

    chat = modelo_de_chat(modelo) if generador is None else generador
    with medir(tiempos, "generacion"):
        respuesta = chat.invoke(prompt)

    tokens = dict(respuesta.usage_metadata) if respuesta.usage_metadata else None

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "pregunta": pregunta,
        "k": k,
        "modelo": modelo,
        "origen": origen,
        "tiempos_ms": {
            etapa: round(segundos * 1000, 2) for etapa, segundos in tiempos.items()
        },
        "tiempo_total_ms": round(sum(tiempos.values()) * 1000, 2),
        "tokens": tokens,
        "costo_usd": round(costo_de(tokens), 10),
        "fuentes": sorted(set(citas.values())),
        "respuesta": respuesta.content
        if isinstance(respuesta.content, str)
        else str(respuesta.content),
    }


def anotar(registro: dict, archivo: Path = REGISTRO) -> Path:
    """Añade una línea JSON al final del registro, sin reescribir lo anterior."""
    with open(archivo, "a", encoding="utf-8") as salida:
        salida.write(json.dumps(registro, ensure_ascii=False) + "\n")
    return archivo


def leer_registros(archivo: Path = REGISTRO) -> list[dict]:
    """Lee el JSON Lines completo; una línea, un objeto."""
    if not archivo.exists():
        return []
    return [
        json.loads(linea)
        for linea in archivo.read_text(encoding="utf-8").splitlines()
        if linea.strip()
    ]


def resumen(registros: list[dict]) -> dict:
    """Promedios de latencia y costo sobre las corridas dadas."""
    if not registros:
        return {"consultas": 0, "latencia_media_ms": 0.0, "costo_total_usd": 0.0}

    return {
        "consultas": len(registros),
        "latencia_media_ms": round(
            sum(registro["tiempo_total_ms"] for registro in registros) / len(registros),
            2,
        ),
        "generacion_media_ms": round(
            sum(registro["tiempos_ms"]["generacion"] for registro in registros)
            / len(registros),
            2,
        ),
        "costo_total_usd": round(
            sum(registro["costo_usd"] for registro in registros), 10
        ),
    }


def main() -> int:
    """Corre las consultas, anota cada registro y muestra el resumen."""
    registros = []
    for pregunta, k in CONSULTAS:
        registro = registrar_consulta(pregunta, k=k)
        anotar(registro)
        registros.append(registro)
        tokens_entrada = (
            registro["tokens"]["input_tokens"] if registro["tokens"] else None
        )
        print(
            f"k={registro['k']}  input_tokens={tokens_entrada}"
            f"  total={registro['tiempo_total_ms']} ms"
            f"  costo=${registro['costo_usd']:.8f}  {pregunta[:40]}"
        )

    print(f"\n{len(registros)} registros anotados en {REGISTRO.name}")
    print(json.dumps(resumen(registros), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

