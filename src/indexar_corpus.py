"""Indexación del corpus del Hotel Amaru (U2.5-03, Bloque 24).

Junta las dos piezas del bloque: el chunking de la lección anterior y los
embeddings reales de Gemini, y guarda el resultado en disco para que el flujo
de consulta no vuelva a calcular nada.

Cuatro decisiones que este módulo deja explícitas:

- **Corpus propio**: los documentos viven en ``datos/corpus_hotel/``, son
  cortos, tratan del mismo dominio y declaran su procedencia en el
  front-matter. No son párrafos genéricos.
- **Chunking antes de ningún embedding**: ``RecursiveCharacterTextSplitter``
  con 320 caracteres y 40 de solape; el solape evita cortar una respuesta a
  medias entre dos chunks.
- **Embeddings reales**: ``GoogleGenerativeAIEmbeddings`` con
  ``models/gemini-embedding-001``. Aquí no hay vectores simulados; la suite de
  pruebas inyecta otro ``embeddings`` para no gastar cuota.
- **Índice incremental**: el id de cada chunk es un SHA-256 de su fuente y su
  texto. Volver a correr el script no duplica nada: los ids ya presentes se
  omiten y sólo los chunks nuevos llegan a la API.

La carpeta ``vectorstore/`` está en ``.gitignore``: es contenido regenerable,
se reconstruye corriendo el script.

Uso:
    python src/indexar_corpus.py
    python src/indexar_corpus.py --reconstruir
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parents[1]
CORPUS = RAIZ / "datos" / "corpus_hotel"
PERSIST = RAIZ / "vectorstore"
COLECCION = "hotel_amaru"
MODELO_EMBEDDINGS = "models/gemini-embedding-001"

CHUNK_SIZE = 320
CHUNK_OVERLAP = 40

# El .env está en la raíz del repositorio, un nivel arriba de src/.
load_dotenv(RAIZ / ".env")


def leer_front_matter(texto: str) -> tuple[dict[str, str], str]:
    """Separa el front-matter ``---`` del cuerpo y devuelve ambos.

    El formato es intencionalmente mínimo (``clave: valor`` por línea) para no
    depender de un parser YAML: el corpus lo escribe el propio proyecto y sólo
    necesita título, fuente y sección.
    """
    lineas = texto.splitlines()
    if not lineas or lineas[0].strip() != "---":
        return {}, texto.strip()

    metadatos: dict[str, str] = {}
    for posicion, linea in enumerate(lineas[1:], start=1):
        if linea.strip() == "---":
            cuerpo = "\n".join(lineas[posicion + 1 :]).strip()
            return metadatos, cuerpo
        if ":" in linea:
            clave, valor = linea.split(":", 1)
            metadatos[clave.strip()] = valor.strip().strip('"').strip("'")
    return {}, texto.strip()


def cargar_documentos(carpeta: Path = CORPUS) -> list[dict[str, str]]:
    """Lee los ``*.md`` de ``carpeta`` en orden alfabético.

    Devuelve diccionarios con ``texto``, ``fuente`` (nombre del fichero, la
    cita que verá quien consulte) y los metadatos declarados en el
    front-matter. Falla si la carpeta no existe o está vacía: es preferible un
    error temprano a indexar un corpus vacío y descubrirlo en la consulta.
    """
    if not carpeta.is_dir():
        raise FileNotFoundError(f"No existe el corpus: {carpeta}")

    documentos: list[dict[str, str]] = []
    for ruta in sorted(carpeta.glob("*.md")):
        metadatos, cuerpo = leer_front_matter(ruta.read_text(encoding="utf-8"))
        if not cuerpo:
            raise ValueError(f"{ruta.name} quedó vacío después del front-matter")
        documentos.append({
            "texto": cuerpo,
            "fuente": ruta.name,
            "titulo": metadatos.get("titulo", ruta.stem),
            "seccion": metadatos.get("seccion", ""),
            "procedencia": metadatos.get("fuente", ""),
        })

    if not documentos:
        raise ValueError(f"El corpus de {carpeta} no tiene ningún .md")
    return documentos


def trocear(
    documentos: list[dict[str, str]],
    chunk_size: int = CHUNK_SIZE,
    chunk_overlap: int = CHUNK_OVERLAP,
) -> list[dict[str, str]]:
    """Parte cada documento en chunks, conservando la cita en los metadatos.

    ``page_content`` queda limpio (sin el front-matter) y ``fuente`` viaja en
    los metadatos de cada chunk: así la recuperación puede citar el fichero del
    que salió el fragmento, aunque una respuesta use el chunk 2 de un documento
    y el 0 de otro.
    """
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    divisor = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )

    chunks: list[dict[str, str]] = []
    for documento in documentos:
        piezas = divisor.create_documents(
            [documento["texto"]],
            metadatas=[{
                "fuente": documento["fuente"],
                "titulo": documento["titulo"],
                "seccion": documento["seccion"],
                "procedencia": documento["procedencia"],
            }],
        )
        for posicion, pieza in enumerate(piezas):
            chunks.append({
                "texto": pieza.page_content,
                "fuente": documento["fuente"],
                "posicion": str(posicion),
                "titulo": documento["titulo"],
                "seccion": documento["seccion"],
                "procedencia": documento["procedencia"],
            })
    return chunks


def verificar_integridad(
    chunks: list[dict[str, str]],
    documentos: list[dict[str, str]],
) -> dict[str, object]:
    """Comprobación local, sin costo de API, antes de calcular embeddings.

    Detecta los tres fallos silenciosos del chunking: chunks vacíos, chunks
    duplicados y pérdida de texto (que la suma de los chunks quede por debajo
    del corpus de origen, descontando el solape).
    """
    vacios = [i for i, chunk in enumerate(chunks) if not chunk["texto"].strip()]
    textos = [chunk["texto"] for chunk in chunks]
    duplicados = len(textos) - len(set(textos))
    caracteres_chunks = sum(len(texto) for texto in textos)
    caracteres_corpus = sum(len(documento["texto"]) for documento in documentos)

    return {
        "chunks": len(chunks),
        "vacios": vacios,
        "duplicados": duplicados,
        "caracteres_chunks": caracteres_chunks,
        "caracteres_corpus": caracteres_corpus,
        "sin_perdida": caracteres_chunks >= caracteres_corpus,
    }


def id_de_chunk(fuente: str, texto: str) -> str:
    """Id estable y reproducible: SHA-256 de la fuente más el texto.

    Cambia si cambia el texto (se reindexa ese chunk) y no cambia entre
    corridas ni entre máquinas, que es lo que hace posible el índice
    incremental sin tabla de estado aparte.
    """
    semilla = f"{fuente}|{texto}".encode("utf-8")
    return hashlib.sha256(semilla).hexdigest()[:24]


def ids_de_chunks(chunks: list[dict[str, str]]) -> list[str]:
    """Aplica :func:`id_de_chunk` a cada chunk, en orden."""
    return [id_de_chunk(chunk["fuente"], chunk["texto"]) for chunk in chunks]


def crear_embeddings(modelo: str = MODELO_EMBEDDINGS):
    """Devuelve el modelo de embeddings real de Gemini.

    Se importa aquí y no arriba para que las pruebas puedan importar este
    módulo (y sus funciones puras) sin construir ningún cliente de red.
    """
    import os

    from langchain_google_genai import GoogleGenerativeAIEmbeddings

    if not os.environ.get("GEMINI_API_KEY"):
        raise SystemExit(
            "Falta GEMINI_API_KEY. Defínela en el .env de la raíz y reintenta."
        )
    return GoogleGenerativeAIEmbeddings(model=modelo)


def abrir_indice(persist: Path = PERSIST, embeddings=None):
    """Abre (o crea) la colección persistida; no calcula ningún embedding."""
    from langchain_chroma import Chroma

    if embeddings is None:
        embeddings = crear_embeddings()

    return Chroma(
        collection_name=COLECCION,
        persist_directory=str(persist),
        embedding_function=embeddings,
    )


def ids_indexados(store) -> set[str]:
    """Devuelve los ids que ya están en la colección."""
    try:
        presentes = store.get(include=[])["ids"]
    except (TypeError, ValueError):
        presentes = store.get()["ids"]
    return set(presentes)


def vaciar_indice(persist: Path = PERSIST, embeddings=None) -> bool:
    """Vacía la colección del índice para reindexar desde cero.

    Se borra la **colección**, no la carpeta. Borrar el directorio mientras el
    cliente de Chroma sigue vivo en el proceso deja una colección en memoria
    que responde con los ids viejos: el índice "reconstruido" quedaría vacío por
    fuera y completo por dentro. ``delete_collection`` es la vía soportada y se
    comporta igual en una corrida desde cero.
    """
    if not persist.exists():
        return False

    store = abrir_indice(persist, embeddings=embeddings)
    try:
        store.delete_collection()
    except (KeyError, ValueError):
        #No había colección previa: nada que vaciar.
        return False
    return True



def indexar(
    carpeta: Path = CORPUS,
    persist: Path = PERSIST,
    reconstruir: bool = False,
    embeddings=None,
    chunk_size: int = CHUNK_SIZE,
    chunk_overlap: int = CHUNK_OVERLAP,
) -> dict[str, object]:
    """Indexa el corpus y devuelve el resumen de lo que hizo.

    Con ``reconstruir`` vacía la colección y vuelve a empezar. Sin
    ``reconstruir`` es incremental: sólo envía a la API los chunks cuyo id no
    está todavía en la colección, así que correrlo dos veces seguidas no gasta
    embeddings ni duplica documentos.
    """
    documentos = cargar_documentos(carpeta)
    chunks = trocear(documentos, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    integridad = verificar_integridad(chunks, documentos)

    if integridad["vacios"] or integridad["duplicados"]:
        raise ValueError(f"Chunking inválido: {integridad}")
    if not integridad["sin_perdida"]:
        raise ValueError(f"El chunking perdió texto: {integridad}")

    if reconstruir:
        vaciar_indice(persist, embeddings=embeddings)

    store = abrir_indice(persist, embeddings=embeddings)
    ya_presentes = ids_indexados(store)

    ids = ids_de_chunks(chunks)
    nuevos = [
        (chunk, id_chunk)
        for chunk, id_chunk in zip(chunks, ids)
        if id_chunk not in ya_presentes
    ]

    if nuevos:
        from langchain_core.documents import Document

        store.add_documents(
            documents=[
                Document(
                    page_content=chunk["texto"],
                    metadata={
                        "fuente": chunk["fuente"],
                        "posicion": chunk["posicion"],
                        "titulo": chunk["titulo"],
                        "seccion": chunk["seccion"],
                        "procedencia": chunk["procedencia"],
                    },
                )
                for chunk, _ in nuevos
            ],
            ids=[id_chunk for _, id_chunk in nuevos],
        )

    return {
        "documentos": len(documentos),
        "chunks": len(chunks),
        "nuevos": len(nuevos),
        "reutilizados": len(chunks) - len(nuevos),
        "indice_reutilizado": not nuevos,
        "total_en_indice": store._collection.count(),
        "persist_directory": str(persist),
        "chunk_size": chunk_size,
        "chunk_overlap": chunk_overlap,
        "integridad": integridad,
    }


def main() -> int:
    """Entry point del script: indexa el corpus y lo cuenta por pantalla."""
    analizador = argparse.ArgumentParser(
        description="Indexa datos/corpus_hotel en vectorstore/ con Gemini."
    )
    analizador.add_argument(
        "--reconstruir",
        action="store_true",
        help="vacía la colección y reindexa el corpus completo",
    )
    analizador.add_argument("--corpus", type=Path, default=CORPUS)
    analizador.add_argument("--persist", type=Path, default=PERSIST)
    analizador.add_argument("--chunk-size", type=int, default=CHUNK_SIZE)
    analizador.add_argument("--overlap", type=int, default=CHUNK_OVERLAP)
    argumentos = analizador.parse_args()

    resumen = indexar(
        carpeta=argumentos.corpus,
        persist=argumentos.persist,
        reconstruir=argumentos.reconstruir,
        chunk_size=argumentos.chunk_size,
        chunk_overlap=argumentos.overlap,
    )

    print(f"Documentos leídos: {resumen['documentos']}")
    print(f"Chunks generados: {resumen['chunks']}")
    print(f"Chunks nuevos enviados a la API: {resumen['nuevos']}")
    print(f"Chunks ya indexados (sin costo): {resumen['reutilizados']}")
    print(f"Total en la colección: {resumen['total_en_indice']}")
    print(f"Índice persistido en: {resumen['persist_directory']}")

    if resumen["indice_reutilizado"]:
        print("El índice ya estaba completo: no se gastó ninguna llamada de embeddings.")
    return 0


if __name__ == "__main__":
    sys.exit(main())


