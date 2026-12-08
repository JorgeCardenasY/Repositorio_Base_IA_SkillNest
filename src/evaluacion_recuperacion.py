"""Evaluación de la recuperación del flujo RAG (U2.5-12, Bloque 27).

Mide la recuperación con precisión@k y recall@k sobre el índice persistido, y
guarda la corrida en ``resultados_evaluacion.txt`` para poder compararla con la
siguiente vez que cambie un ``chunk_size``, un ``k`` o el corpus.

Cómo se etiqueta: cada caso declara ``etiquetas`` con la forma
``fichero#posicion``, leída **en el corpus** y no en la salida del retriever. La
etiqueta se traduce al id del chunk con el mismo SHA-256 que usa la indexación
(:func:`indexar_corpus.id_de_chunk`), así que el conjunto de evaluación no
depende de la herramienta que se está midiendo.

Un caso sin etiquetas es un control negativo: una pregunta que el corpus no
puede responder. Su recall es ``None`` (no hay nada que recuperar) y se excluye
del promedio, que es lo que la lección llama "n/a".

Uso:
    python src/evaluacion_recuperacion.py
    python src/evaluacion_recuperacion.py --k 5 --salida resultados_evaluacion_k5.txt
"""

from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

from indexar_corpus import (
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    CORPUS,
    abrir_indice,
    cargar_documentos,
    id_de_chunk,
    trocear,
)

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "resultados_evaluacion.txt"
K_POR_DEFECTO = 3

# Doce preguntas sobre zonas distintas del corpus, etiquetadas leyendo los
# ficheros de datos/corpus_hotel/. Las dos últimas cubren documentación técnica
# del repositorio y no datos del hotel, para que la evaluación no mida un solo
# tipo de consulta. La última no tiene etiquetas: es el control negativo.
CASOS: list[dict] = [
    {
        "pregunta": "¿A que hora es el check-in en el Hotel Amaru?",
        "etiquetas": {"03_horarios.md#0"},
    },
    {
        "pregunta": "¿Cual es el telefono de reservas del hotel?",
        "etiquetas": {"02_ubicacion_contacto.md#0"},
    },
    {
        "pregunta": "¿Que incluye una habitacion superior?",
        "etiquetas": {"01_habitaciones.md#1"},
    },
    {
        "pregunta": "¿Que diferencia hay entre la habitacion estandar y la superior?",
        "etiquetas": {"01_habitaciones.md#2"},
    },
    {
        "pregunta": "¿El hotel tiene salones para eventos corporativos?",
        "etiquetas": {"04_restaurant_eventos.md#2"},
    },
    {
        "pregunta": "¿Cada cuanto se renueva la carta del restaurant?",
        "etiquetas": {"04_restaurant_eventos.md#1"},
    },
    {
        "pregunta": "¿Que pasa si la API responde con un error 429?",
        "etiquetas": {"05_cliente_reintentos.md#2", "05_cliente_reintentos.md#3"},
    },
    {
        "pregunta": "¿Cuantos intentos hace el cliente antes de rendirse?",
        "etiquetas": {"05_cliente_reintentos.md#3"},
    },
    {
        "pregunta": "¿De donde salen los tokens para calcular el costo de una llamada?",
        "etiquetas": {"06_costo_consumo.md#1"},
    },
    {
        "pregunta": "¿Quien aprueba que se active una version nueva del prompt?",
        "etiquetas": {"07_supervision.md#0", "07_supervision.md#1"},
    },
    {
        "pregunta": "¿La pregunta del huesped se escribe en el log?",
        "etiquetas": {"10_privacidad_logs.md#1"},
    },
    {
        "pregunta": "¿Cual es la politica de cancelacion de vuelos de la aerolinea?",
        "etiquetas": set(),
    },
]


def mapa_de_etiquetas(carpeta: Path = CORPUS) -> dict[str, str]:
    """Traduce ``fichero#posicion`` al id del chunk, leyendo el corpus."""
    mapa: dict[str, str] = {}
    for chunk in trocear(cargar_documentos(carpeta)):
        etiqueta = f"{chunk['fuente']}#{chunk['posicion']}"
        mapa[etiqueta] = id_de_chunk(chunk["fuente"], chunk["texto"])
    return mapa


def ids_relevantes(caso: dict, mapa: dict[str, str]) -> set[str]:
    """Ids de los chunks que el caso marcó como relevantes."""
    etiquetas = caso.get("etiquetas", set())
    desconocidas = set(etiquetas) - set(mapa)
    if desconocidas:
        raise KeyError(f"Etiquetas que no existen en el corpus: {sorted(desconocidas)}")
    return {mapa[etiqueta] for etiqueta in etiquetas}


def precision_at_k(ids_recuperados: list[str], relevantes: set[str]) -> float:
    """Fracción de los ids recuperados que son relevantes (0.0 si no hay ninguno)."""
    if not ids_recuperados:
        return 0.0
    acertados = [i for i in ids_recuperados if i in relevantes]
    return len(acertados) / len(ids_recuperados)


def recall_at_k(ids_recuperados: list[str], relevantes: set[str]) -> float | None:
    """Fracción de los ids relevantes que se recuperaron (None si no hay ninguno)."""
    if not relevantes:
        return None
    acertados = [i for i in ids_recuperados if i in relevantes]
    return len(acertados) / len(relevantes)


def promediar(valores) -> float:
    """Promedio que ignora los None y evita dividir por cero."""
    validos = [valor for valor in valores if valor is not None]
    return sum(validos) / len(validos) if validos else 0.0


def mapa_texto_id(store) -> dict[str, str]:
    """Mapa ``texto del chunk -> id`` leído del índice.

    Chroma devuelve el id en ``Document.id``, pero no en todas las versiones:
    este mapa es el respaldo que evita que un cambio de versión convierta todas
    las métricas en 0.0 sin avisar.
    """
    contenido = store.get()
    return dict(zip(contenido.get("documents", []), contenido.get("ids", [])))


def id_de_documento(documento, por_texto: dict[str, str]) -> str:
    """Id de un chunk recuperado, sin depender de la versión de la librería."""
    directo = getattr(documento, "id", None)
    if directo:
        return directo
    en_metadata = documento.metadata.get("id")
    if en_metadata:
        return en_metadata
    return por_texto.get(documento.page_content, "")


def evaluar_recuperacion(
    store,
    casos: list[dict] | None = None,
    k: int = K_POR_DEFECTO,
    mapa: dict[str, str] | None = None,
) -> tuple[list[dict], float, float]:
    """Corre cada caso contra el retriever real y promedia precisión y recall."""
    casos = CASOS if casos is None else casos
    mapa = mapa_de_etiquetas() if mapa is None else mapa
    por_texto = mapa_texto_id(store)

    resultados: list[dict] = []
    for caso in casos:
        documentos = store.similarity_search(caso["pregunta"], k=k)
        ids_recuperados = [
            id_de_documento(documento, por_texto) for documento in documentos
        ][:k]
        relevantes = ids_relevantes(caso, mapa)
        resultados.append({
            "pregunta": caso["pregunta"],
            "ids_recuperados": ids_recuperados,
            "precision": precision_at_k(ids_recuperados, relevantes),
            "recall": recall_at_k(ids_recuperados, relevantes),
        })

    return (
        resultados,
        promediar(resultado["precision"] for resultado in resultados),
        promediar(resultado["recall"] for resultado in resultados),
    )


def barrido_de_k(
    store,
    casos: list[dict] | None = None,
    valores: tuple[int, ...] = (1, 3, 5),
    mapa: dict[str, str] | None = None,
) -> list[dict]:
    """Evalúa varios ``k`` con una sola consulta por pregunta.

    Recuperar el máximo de una vez y recortar a cada ``k`` evita multiplicar
    llamadas de embeddings: el índice es el mismo, sólo cambia cuántos chunks se
    consideran recuperados.
    """
    casos = CASOS if casos is None else casos
    mapa = mapa_de_etiquetas() if mapa is None else mapa
    por_texto = mapa_texto_id(store)
    maximo = max(valores)

    recuperados = [
        [
            id_de_documento(documento, por_texto)
            for documento in store.similarity_search(caso["pregunta"], k=maximo)
        ]
        for caso in casos
    ]

    tabla: list[dict] = []
    for k in valores:
        resultados = []
        for caso, ids in zip(casos, recuperados):
            relevantes = ids_relevantes(caso, mapa)
            recortados = ids[:k]
            resultados.append({
                "precision": precision_at_k(recortados, relevantes),
                "recall": recall_at_k(recortados, relevantes),
            })
        tabla.append({
            "k": k,
            "precision": promediar(resultado["precision"] for resultado in resultados),
            "recall": promediar(resultado["recall"] for resultado in resultados),
        })
    return tabla


def lineas_de_resultado(resultados: list[dict]) -> list[str]:
    """Una línea por pregunta, con el formato que documenta la lección."""
    lineas = []
    for resultado in resultados:
        recall_txt = "n/a" if resultado["recall"] is None else f"{resultado['recall']:.2f}"
        lineas.append(
            f"{resultado['precision']:.2f}  {recall_txt}  {resultado['pregunta']}"
        )
    return lineas


def escribir_resultado(
    resultados: list[dict],
    precision: float,
    recall: float,
    archivo: Path = SALIDA,
    k: int = K_POR_DEFECTO,
    chunk_size: int = CHUNK_SIZE,
    chunk_overlap: int = CHUNK_OVERLAP,
) -> Path:
    """Guarda fecha, configuración, una línea por caso y el promedio.

    La línea de configuración se escribe a mano y no se lee del índice: es el
    registro de con qué parámetros se hizo esta corrida, y es lo que permite
    comparar dos archivos sabiendo qué cambió.
    """
    contenido = [
        f"Fecha: {date.today().isoformat()}",
        f"Configuracion: k={k}, chunk_size={chunk_size}, chunk_overlap={chunk_overlap}",
        "",
        *lineas_de_resultado(resultados),
        "",
        f"promedio -> precision: {precision:.3f}  recall: {recall:.3f}",
    ]
    archivo.write_text("\n".join(contenido) + "\n", encoding="utf-8")
    return archivo


def main() -> int:
    """Evalúa el índice persistido, escribe el registro y muestra el trade-off."""
    analizador = argparse.ArgumentParser(
        description="Mide precision@k y recall@k de la recuperación."
    )
    analizador.add_argument("--k", type=int, default=K_POR_DEFECTO)
    analizador.add_argument("--salida", type=Path, default=SALIDA)
    analizador.add_argument(
        "--sin-barrido",
        action="store_true",
        help="omite el barrido de k y sólo evalúa el k indicado",
    )
    argumentos = analizador.parse_args()

    store = abrir_indice()
    mapa = mapa_de_etiquetas()

    resultados, precision, recall = evaluar_recuperacion(
        store, k=argumentos.k, mapa=mapa
    )
    for linea in lineas_de_resultado(resultados):
        print(linea)
    print(f"\npromedio -> precision: {precision:.3f}  recall: {recall:.3f}")

    destino = escribir_resultado(
        resultados, precision, recall, archivo=argumentos.salida, k=argumentos.k
    )
    print(f"Resultados guardados en {destino.name}")

    if not argumentos.sin_barrido:
        print("\nbarrido de k (mismas 12 preguntas, un solo barrido del índice):")
        for fila in barrido_de_k(store, mapa=mapa):
            print(
                f"  k={fila['k']}  precision: {fila['precision']:.3f}"
                f"  recall: {fila['recall']:.3f}"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())


