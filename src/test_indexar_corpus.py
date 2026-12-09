"""Verificación de la indexación del corpus (Bloque 24).

CMID 20422 / U2.5-03. Cubre los tres escenarios de la sección "Cómo se
prueba": la carpeta del índice se crea con contenido, un proceso nuevo se
reconecta sin volver a llamar a ``from_documents`` y el índice no se versiona.

La suite usa ``DeterministicFakeEmbedding`` en lugar del modelo real: los
embeddings de Gemini exigen red y cuota, y el objetivo aquí es el chunking, los
ids y la persistencia, no el proveedor. La corrida real está documentada en el
mensaje del commit de ``src/indexar_corpus.py``: 42 chunks, 10 documentos.
"""

from pathlib import Path

import pytest
from langchain_core.embeddings import DeterministicFakeEmbedding

import indexar_corpus
from indexar_corpus import (
    abrir_indice,
    cargar_documentos,
    id_de_chunk,
    ids_de_chunks,
    ids_indexados,
    indexar,
    leer_front_matter,
    trocear,
    verificar_integridad,
)

RAIZ = Path(__file__).resolve().parents[1]
CORPUS = RAIZ / "datos" / "corpus_hotel"


@pytest.fixture(scope="module")
def documentos():
    return cargar_documentos(CORPUS)


@pytest.fixture(scope="module")
def embeddings():
    #Dimensión chica: sólo interesa que sea determinista, no que sea buena.
    return DeterministicFakeEmbedding(size=16)


@pytest.fixture
def indice(tmp_path):
    return tmp_path / "vectorstore"


def test_el_corpus_tiene_al_menos_cinco_documentos_propios(documentos):
    assert len(documentos) >= 5


def test_cada_documento_declara_su_procedencia(documentos):
    for documento in documentos:
        #Sin procedencia, la cita de una respuesta no se puede auditar.
        assert documento["fuente"].endswith(".md")
        assert documento["procedencia"], documento["fuente"]
        assert len(documento["texto"]) > 200


def test_leer_front_matter_separa_metadatos_y_cuerpo():
    metadatos, cuerpo = leer_front_matter(
        "---\ntitulo: Prueba\nfuente: \"sitio oficial\"\n---\n\nCuerpo del documento.\n"
    )
    assert metadatos == {"titulo": "Prueba", "fuente": "sitio oficial"}
    assert cuerpo == "Cuerpo del documento."


def test_leer_front_matter_sin_cabecera_devuelve_el_texto_completo():
    metadatos, cuerpo = leer_front_matter("Sin cabecera.\n")
    assert metadatos == {}
    assert cuerpo == "Sin cabecera."


def test_trocear_no_pierde_texto_ni_duplica_chunks(documentos):
    chunks = trocear(documentos)
    informe = verificar_integridad(chunks, documentos)

    assert informe["vacios"] == []
    assert informe["duplicados"] == 0
    assert informe["sin_perdida"] is True
    #El solape repite texto, por eso la suma de chunks es mayor o igual.
    assert informe["caracteres_chunks"] >= informe["caracteres_corpus"]


def test_cada_chunk_conserva_la_fuente_de_su_documento(documentos):
    chunks = trocear(documentos)
    fuentes = {chunk["fuente"] for chunk in chunks}
    assert fuentes == {documento["fuente"] for documento in documentos}


def test_las_cuatro_claves_de_la_cita_sobreviven_al_troceado_y_al_indice(
    documentos, embeddings, indice
):
    """Título, sección y procedencia no se pierden entre el .md y la cita."""
    claves = {"fuente", "titulo", "seccion", "procedencia"}

    for chunk in trocear(documentos):
        assert claves <= set(chunk)

    indexar(persist=indice, embeddings=embeddings)
    metadatos = abrir_indice(indice, embeddings=embeddings).get()["metadatas"]
    assert metadatos
    for metadata in metadatos:
        assert claves <= set(metadata)


def test_el_id_de_chunk_es_determinista_y_depende_del_texto():
    primero = id_de_chunk("a.md", "texto del chunk")
    segundo = id_de_chunk("a.md", "texto del chunk")
    assert primero == segundo
    assert primero != id_de_chunk("a.md", "texto cambiado")
    assert primero != id_de_chunk("b.md", "texto del chunk")
    assert len(primero) == 24


def test_los_ids_de_todos_los_chunks_son_unicos(documentos):
    ids = ids_de_chunks(trocear(documentos))
    assert len(ids) == len(set(ids))


def test_indexar_persiste_el_corpus_y_conserva_la_fuente(documentos, embeddings, indice):
    resumen = indexar(persist=indice, embeddings=embeddings)

    assert resumen["documentos"] == len(documentos)
    assert resumen["nuevos"] == resumen["chunks"]
    assert resumen["total_en_indice"] == resumen["chunks"]
    assert (indice / "chroma.sqlite3").exists()

    metadatos = abrir_indice(indice, embeddings=embeddings).get()["metadatas"]
    assert {m["fuente"] for m in metadatos} == {
        documento["fuente"] for documento in documentos
    }


def test_una_segunda_corrida_no_duplica_ni_vuelve_a_llamar_a_la_api(
    embeddings, indice
):
    primera = indexar(persist=indice, embeddings=embeddings)
    segunda = indexar(persist=indice, embeddings=embeddings)

    assert segunda["nuevos"] == 0
    assert segunda["reutilizados"] == primera["chunks"]
    assert segunda["indice_reutilizado"] is True
    assert segunda["total_en_indice"] == primera["total_en_indice"]


def test_reconstruir_reindexa_el_corpus_completo(embeddings, indice):
    primera = indexar(persist=indice, embeddings=embeddings)
    segunda = indexar(persist=indice, embeddings=embeddings, reconstruir=True)

    assert segunda["nuevos"] == primera["chunks"]
    assert segunda["total_en_indice"] == primera["chunks"]


def test_el_indice_se_reutiliza_sin_volver_a_calcular_embeddings(indice, embeddings):
    indexar(persist=indice, embeddings=embeddings)

    #Proceso nuevo: se reconecta al índice existente, como el script de consulta.
    store = abrir_indice(indice, embeddings=embeddings)
    assert store._collection.count() == len(ids_indexados(store))
    assert store._collection.count() > 0


def test_verificar_integridad_detecta_vacios_duplicados_y_perdida():
    documentos = [{"texto": "a" * 100}]
    chunks = [{"texto": ""}, {"texto": "abc"}, {"texto": "abc"}]

    informe = verificar_integridad(chunks, documentos)

    assert informe["vacios"] == [0]
    assert informe["duplicados"] == 1
    assert informe["sin_perdida"] is False


def test_cargar_documentos_falla_si_la_carpeta_no_existe(tmp_path):
    with pytest.raises(FileNotFoundError):
        cargar_documentos(tmp_path / "no_existe")


def test_vectorstore_esta_en_el_gitignore():
    #El índice es contenido regenerable: si se versiona, infla el repositorio.
    ignorados = (RAIZ / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert "vectorstore/" in [linea.strip() for linea in ignorados]
    assert indexar_corpus.PERSIST.name == "vectorstore"
