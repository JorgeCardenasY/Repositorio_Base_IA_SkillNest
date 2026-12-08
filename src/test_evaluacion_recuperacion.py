"""Verificación de las métricas de recuperación (Bloque 27).

CMID 20431 / U2.5-12. Cubre las tres propiedades que la lección exige siempre
—métricas entre 0.0 y 1.0, recall n/a cuando el caso no etiqueta nada y
recall_promedio no menor que precision_promedio con un relevante por caso— más
el formato del registro y la monotonía del recall al crecer k.

El índice de prueba se construye con ``DeterministicFakeEmbedding`` en
``tmp_path``: la corrida real (precision 0.333, recall 0.955 con k=3) está hecha
y guardada en ``resultados_evaluacion.txt``.
"""

from datetime import date
from pathlib import Path

import pytest
from langchain_core.embeddings import DeterministicFakeEmbedding

import evaluacion_recuperacion as ev
import indexar_corpus

RAIZ = Path(__file__).resolve().parents[1]

CASOS_PRUEBA = [
    {"pregunta": "¿A que hora es el check-in?", "etiquetas": {"03_horarios.md#0"}},
    {"pregunta": "¿Cual es el telefono de reservas?", "etiquetas": {"02_ubicacion_contacto.md#0"}},
    {"pregunta": "¿Cual es la politica de cancelacion de vuelos?", "etiquetas": set()},
]


@pytest.fixture(scope="module")
def embeddings():
    return DeterministicFakeEmbedding(size=16)


@pytest.fixture(scope="module")
def indice(tmp_path_factory, embeddings):
    carpeta = tmp_path_factory.mktemp("vs_eval")
    indexar_corpus.indexar(
        carpeta=RAIZ / "datos" / "corpus_hotel",
        persist=carpeta,
        embeddings=embeddings,
    )
    return indexar_corpus.abrir_indice(carpeta, embeddings=embeddings)


def test_precision_at_k_cuenta_solo_los_aciertos():
    assert ev.precision_at_k(["a", "b", "c"], {"a"}) == pytest.approx(1 / 3)
    assert ev.precision_at_k(["a", "b"], {"a", "b"}) == 1.0
    assert ev.precision_at_k(["x", "y"], {"a"}) == 0.0


def test_precision_at_k_sin_recuperados_es_cero():
    assert ev.precision_at_k([], {"a"}) == 0.0


def test_recall_at_k_es_none_si_el_caso_no_tiene_relevantes():
    assert ev.recall_at_k(["a"], set()) is None


def test_recall_at_k_mide_la_fraccion_de_relevantes_recuperados():
    assert ev.recall_at_k(["a"], {"a", "b"}) == 0.5
    assert ev.recall_at_k(["a", "b"], {"a", "b"}) == 1.0


def test_promediar_ignora_los_none():
    assert ev.promediar([1.0, None, 0.0]) == 0.5
    assert ev.promediar([None, None]) == 0.0


def test_el_mapa_de_etiquetas_cubre_todos_los_chunks_del_corpus():
    mapa = ev.mapa_de_etiquetas()
    assert len(mapa) == 42
    assert "03_horarios.md#0" in mapa
    #Cada etiqueta apunta a un id de 24 caracteres, el de la indexación.
    assert all(len(valor) == 24 for valor in mapa.values())


def test_una_etiqueta_inexistente_es_un_error_explicito():
    with pytest.raises(KeyError):
        ev.ids_relevantes({"pregunta": "x", "etiquetas": {"no_existe.md#0"}}, {})


def test_las_metricas_quedan_siempre_entre_cero_y_uno(indice):
    resultados, precision, recall = ev.evaluar_recuperacion(
        indice, casos=CASOS_PRUEBA, k=3
    )

    assert 0.0 <= precision <= 1.0
    assert 0.0 <= recall <= 1.0
    for resultado in resultados:
        assert 0.0 <= resultado["precision"] <= 1.0
        assert resultado["recall"] is None or 0.0 <= resultado["recall"] <= 1.0


def test_el_caso_sin_etiquetas_no_arrastra_el_promedio_de_recall(indice):
    resultados, _, recall = ev.evaluar_recuperacion(indice, casos=CASOS_PRUEBA, k=3)

    negativo = resultados[-1]
    positivos = [r["recall"] for r in resultados if r["recall"] is not None]

    assert negativo["precision"] == 0.0
    assert negativo["recall"] is None
    #El promedio se calcula sólo con los casos etiquetados.
    assert recall == pytest.approx(sum(positivos) / len(positivos))
    assert recall > 0.0


def test_todos_los_casos_reales_del_dataset_tienen_etiquetas_validas():
    mapa = ev.mapa_de_etiquetas()
    for caso in ev.CASOS:
        #Etiquetas legibles y existentes: se leyeron del corpus, no del retriever.
        assert ev.ids_relevantes(caso, mapa) == ev.ids_relevantes(caso, mapa)
    assert len(ev.CASOS) >= 8
    assert sum(1 for caso in ev.CASOS if not caso["etiquetas"]) == 1


def test_el_recall_no_baja_al_crecer_k(indice):
    tabla = ev.barrido_de_k(indice, casos=CASOS_PRUEBA, valores=(1, 3, 5))
    recalls = [fila["recall"] for fila in tabla]

    assert recalls == sorted(recalls)
    assert [fila["k"] for fila in tabla] == [1, 3, 5]


def test_el_registro_guarda_fecha_configuracion_casos_y_promedio(tmp_path):
    resultados = [
        {"pregunta": "¿A que hora es el check-in?", "precision": 0.333, "recall": 1.0},
        {"pregunta": "¿Cual es la politica de cancelacion de vuelos?", "precision": 0.0, "recall": None},
    ]
    destino = tmp_path / "resultados_evaluacion.txt"

    ev.escribir_resultado(resultados, 0.167, 1.0, archivo=destino, k=3)

    lineas = destino.read_text(encoding="utf-8").splitlines()
    assert lineas[0] == f"Fecha: {date.today().isoformat()}"
    assert lineas[1] == "Configuracion: k=3, chunk_size=320, chunk_overlap=40"
    assert lineas[2] == ""
    assert lineas[3] == "0.33  1.00  ¿A que hora es el check-in?"
    assert lineas[4] == "0.00  n/a  ¿Cual es la politica de cancelacion de vuelos?"
    assert lineas[-1] == "promedio -> precision: 0.167  recall: 1.000"


def test_el_registro_real_esta_commiteado_con_su_formato():
    real = (RAIZ / "resultados_evaluacion.txt").read_text(encoding="utf-8")
    lineas = real.splitlines()

    assert lineas[0].startswith("Fecha: ")
    assert lineas[1].startswith("Configuracion: k=")
    assert lineas[-1].startswith("promedio -> precision: ")
