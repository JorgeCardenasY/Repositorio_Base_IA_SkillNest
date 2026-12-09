"""Verificación de la recuperación y el prompt dinámico (Bloque 26).

CMID 20428 / U2.5-09. Cubre las cuatro condiciones que la lección exige
siempre: ``citas`` con exactamente ``k`` entradas y claves 1..k, ningún valor
``"desconocida"`` con el índice actual, la pregunta exacta dentro del prompt y
tantos bloques ``[N]`` como chunks recuperados.

Los embeddings son ``DeterministicFakeEmbedding`` y el índice se construye en
``tmp_path``: la actividad pide una corrida real contra Gemini (está hecha y
documentada en el commit), pero la suite no debe depender de la red ni de la
cuota.
"""

from pathlib import Path

import pytest
from langchain_core.documents import Document
from langchain_core.embeddings import DeterministicFakeEmbedding

import indexar_corpus
import recuperacion
from recuperacion import (
    PROMPT_TEMPLATE,
    citas_de_respuesta,
    citas_invalidas,
    construir_prompt,
    descartar_citas_invalidas,
    formatear_contexto,
    recuperar,
)

RAIZ = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def embeddings():
    return DeterministicFakeEmbedding(size=16)


@pytest.fixture(scope="module")
def indice(tmp_path_factory, embeddings):
    carpeta = tmp_path_factory.mktemp("vs")
    resumen = indexar_corpus.indexar(
        carpeta=RAIZ / "datos" / "corpus_hotel",
        persist=carpeta,
        embeddings=embeddings,
    )
    store = indexar_corpus.abrir_indice(carpeta, embeddings=embeddings)
    return store, resumen


def test_formatear_contexto_numera_desde_uno_y_devuelve_el_mapa():
    chunks = [
        Document("Primer fragmento.", metadata={"fuente": "doc0.md"}),
        Document("Segundo fragmento.", metadata={"fuente": "doc2.md"}),
    ]

    contexto, citas = formatear_contexto(chunks)

    assert citas == {1: "doc0.md", 2: "doc2.md"}
    assert contexto.split("\n\n")[0] == "[1] Primer fragmento."
    assert contexto.split("\n\n")[1] == "[2] Segundo fragmento."


def test_un_chunk_sin_fuente_se_marca_como_desconocida():
    _, citas = formatear_contexto([Document("Sin metadata.", metadata={})])
    assert citas == {1: "desconocida"}


def test_la_cita_dice_titulo_y_seccion_ademas_del_fichero():
    chunk = Document(
        "El check-in es desde las 15:00.",
        metadata={
            "fuente": "03_horarios.md",
            "titulo": "Horarios",
            "seccion": "Check-in y check-out",
            "procedencia": "Manual del hotel",
        },
    )

    contexto, citas = formatear_contexto([chunk])

    assert citas == {1: "Horarios · Check-in y check-out (03_horarios.md)"}
    assert contexto.startswith("[1] Horarios · Check-in y check-out (03_horarios.md) El check-in")


def test_el_prompt_conserva_la_pregunta_exacta(indice):
    store, _ = indice
    pregunta = "¿Hasta que hora debo dejar la habitacion?"

    prompt, citas = construir_prompt(pregunta, k=3, store=store)

    assert f"Pregunta: {pregunta}" in prompt
    assert citas


def test_el_contexto_tiene_tantos_bloques_como_chunks_recuperados(indice):
    store, _ = indice

    prompt, citas = construir_prompt("¿Como se calcula el costo?", k=4, store=store)

    contexto = prompt.split("Contexto:\n")[1].split("\n\nPregunta:")[0]
    bloques = [linea for linea in contexto.split("\n\n") if linea.startswith("[")]
    assert len(bloques) == 4
    assert len(citas) == 4


def test_k_es_configurable_y_marca_cuantas_citas_hay(indice):
    store, _ = indice

    for k in (1, 3, 6):
        _, citas = construir_prompt("¿Que incluye la habitacion superior?", k=k, store=store)
        assert sorted(citas) == list(range(1, k + 1))


def test_k_menor_que_uno_es_un_error(indice):
    store, _ = indice

    with pytest.raises(ValueError):
        recuperar("cualquier pregunta", k=0, store=store)


def test_ninguna_cita_del_indice_actual_es_desconocida(indice):
    store, resumen = indice

    _, citas = construir_prompt("¿Cual es el telefono de reservas?", k=5, store=store)

    assert len(citas) == 5
    assert "desconocida" not in citas.values()
    #Cada cita termina en el fichero del corpus del que salió el fragmento.
    existentes = {
        ruta.name for ruta in (RAIZ / "datos" / "corpus_hotel").glob("*.md")
    }
    ficheros = {cita.rsplit("(", 1)[-1].rstrip(")") for cita in citas.values()}
    assert ficheros <= existentes
    assert resumen["total_en_indice"] == 42


def test_recuperar_no_reindexa_ni_recalcula_embeddings(indice, monkeypatch):
    store, _ = indice

    def _prohibido(*args, **kwargs):
        raise AssertionError("construir_prompt no debe reindexar el corpus")

    monkeypatch.setattr(indexar_corpus, "indexar", _prohibido)
    monkeypatch.setattr(store, "add_documents", _prohibido)

    prompt, citas = construir_prompt("¿Tiene restaurant?", k=2, store=store)

    assert prompt.startswith("Responde la pregunta usando SOLO el contexto")
    assert len(citas) == 2


def test_citas_de_respuesta_detecta_los_numeros_citados():
    texto = "El check-in es a las 15:00 [1] y el check-out a las 12:00 [2]."
    assert citas_de_respuesta(texto) == [1, 2]
    assert citas_de_respuesta("Sin citas.") == []


def test_citas_invalidas_detecta_fuentes_que_no_se_entregaron():
    citas = {1: "a.md", 2: "b.md"}
    assert citas_invalidas("Dato respaldado [1] y dato inventado [7].", citas) == [7]


def test_descartar_citas_invalidas_limpia_el_texto_y_reporta_lo_quitado():
    citas = {1: "a.md", 2: "b.md"}
    texto = "El Morro esta a pasos [2]; el desayuno es buffet [9]."

    limpio, descartadas = descartar_citas_invalidas(texto, citas)

    assert descartadas == [9]
    assert "[9]" not in limpio
    assert "[2]" in limpio


def test_descartar_citas_invalidas_no_toca_una_respuesta_bien_citada():
    citas = {1: "a.md", 2: "b.md"}
    texto = "Cuesta 0.002 por mil tokens [1] y se acumula [2]."

    limpio, descartadas = descartar_citas_invalidas(texto, citas)

    assert descartadas == []
    assert limpio == texto


def test_el_prompt_exige_citar_y_admitir_cuando_falta_contexto():
    #La garantia no es del modelo: es de la instruccion que se le entrega.
    assert "Cita la fuente" in PROMPT_TEMPLATE
    assert "dilo explicitamente" in PROMPT_TEMPLATE
    assert recuperacion.SIN_FUENTE == "desconocida"
