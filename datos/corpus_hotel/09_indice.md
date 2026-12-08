---
titulo: Cómo se indexa y se guarda el corpus
fuente: src/indexar_corpus.py (código del repositorio)
seccion: indice
---

# Cómo se indexa y se guarda el corpus

El corpus del proyecto son documentos cortos en datos/corpus_hotel/. El script
src/indexar_corpus.py los trocea, calcula un embedding por chunk y guarda el
resultado en la carpeta vectorstore/, que no se versiona porque es contenido
regenerable.

## Chunking

Se usa RecursiveCharacterTextSplitter con chunk_size de 320 caracteres y
chunk_overlap de 40. Antes de gastar ninguna llamada de embeddings, el script
verifica que no haya chunks vacíos ni duplicados y que la suma de caracteres de
los chunks sea coherente con el texto de origen.

## Embeddings reales

Los vectores se calculan con GoogleGenerativeAIEmbeddings, modelo
models/gemini-embedding-001. No hay vectores simulados ni valores inventados a
mano en el índice real: cada chunk cuesta una llamada a la API.

## Identificadores deterministas e índice incremental

Cada chunk recibe un id que sale de un SHA-256 de su fuente y de su texto. Por
eso volver a correr el script no duplica nada: los ids ya presentes en la
colección se detectan y se omiten, y sólo los chunks nuevos se envían a la API.
Con la opción de reconstrucción el script borra la carpeta y reindexa todo.
