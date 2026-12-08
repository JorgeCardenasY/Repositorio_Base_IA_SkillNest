"""Verificación de la instrumentación de latencia y costo (Bloque 28).

CMID 20434 / U2.5-15. Cubre los dos escenarios de la lección —una línea nueva
por consulta y ``input_tokens`` creciendo al subir ``k``— y las propiedades del
formato: JSON Lines, una corrida por línea, con timestamp, pregunta, k,
tiempos_ms, tiempo_total_ms y tokens.

El generador se inyecta desde la prueba, así que estas corridas se anotan como
``origen="simulado"``. El archivo commiteado mezcla a propósito líneas reales y
simuladas, y cada línea declara cuál es: la lección advierte contra mezclar
corridas descartables con reales sin distinguirlas.
"""

import json
from pathlib import Path

import pytest
from langchain_core.embeddings import DeterministicFakeEmbedding
from langchain_core.messages import AIMessage

import indexar_corpus
import registro_rag as rr

RAIZ = Path(__file__).resolve().parents[1]


TOKENS_POR_DEFECTO = {"input_tokens": 120, "output_tokens": 18, "total_tokens": 138}


class GeneradorFalso:
    """Generador con la misma interfaz que usa ``registrar_consulta``.

    ``tokens=None`` produce un mensaje sin ``usage_metadata``, que es el caso de
    una respuesta que no trae datos de uso.
    """

    def __init__(self, texto="El check-in es desde las 15:00 [1].", tokens=TOKENS_POR_DEFECTO):
        self.texto = texto
        self.tokens = tokens
        self.prompt = ""

    def invoke(self, prompt):
        self.prompt = prompt
        return AIMessage(content=self.texto, usage_metadata=self.tokens)



@pytest.fixture(scope="module")
def embeddings():
    return DeterministicFakeEmbedding(size=16)


@pytest.fixture(scope="module")
def store(tmp_path_factory, embeddings):
    carpeta = tmp_path_factory.mktemp("vs_registro")
    indexar_corpus.indexar(
        carpeta=RAIZ / "datos" / "corpus_hotel",
        persist=carpeta,
        embeddings=embeddings,
    )
    return indexar_corpus.abrir_indice(carpeta, embeddings=embeddings)


def test_costo_de_usa_las_tarifas_del_repositorio():
    #1000 de entrada y 500 de salida con los precios de comparativa_pricing_hotel.
    esperado = 1000 * rr.PRECIO_ENTRADA_GEMINI + 500 * rr.PRECIO_SALIDA_GEMINI
    assert rr.costo_de({"input_tokens": 1000, "output_tokens": 500}) == pytest.approx(esperado)


def test_costo_de_sin_tokens_es_cero():
    assert rr.costo_de(None) == 0.0


def test_medir_registra_la_etapa():
    tiempos: dict[str, float] = {}

    with rr.medir(tiempos, "generacion"):
        pass

    assert "generacion" in tiempos
    assert tiempos["generacion"] >= 0.0


def test_el_registro_tiene_las_claves_que_pide_la_leccion(store):
    registro = rr.registrar_consulta(
        "¿A que hora es el check-in?", k=3, store=store,
        generador=GeneradorFalso(), origen="simulado",
    )

    assert set(registro) >= {
        "timestamp", "pregunta", "k", "tiempos_ms", "tiempo_total_ms", "tokens",
    }
    assert registro["k"] == 3
    assert registro["origen"] == "simulado"
    assert set(registro["tiempos_ms"]) == {"embed_y_busqueda", "generacion"}
    assert registro["tiempo_total_ms"] >= 0.0
    assert registro["tokens"]["total_tokens"] == 138


def test_el_registro_guarda_fuentes_y_respuesta(store):
    registro = rr.registrar_consulta(
        "¿Que incluye la habitacion superior?", k=2, store=store,
        generador=GeneradorFalso(), origen="simulado",
    )

    assert len(registro["fuentes"]) == 2
    assert "15:00" in registro["respuesta"]
    assert registro["costo_usd"] > 0.0


def test_sin_usage_metadata_los_tokens_quedan_en_none(store):
    registro = rr.registrar_consulta(
        "¿Cual es el telefono de reservas?", k=1, store=store,
        generador=GeneradorFalso(tokens=None), origen="simulado",
    )

    assert registro["tokens"] is None
    assert registro["costo_usd"] == 0.0


def test_el_origen_invalido_es_un_error(store):
    with pytest.raises(ValueError):
        rr.registrar_consulta(
            "x", store=store, generador=GeneradorFalso(), origen="inventado"
        )


def test_anotar_agrega_lineas_sin_reescribir_las_anteriores(store, tmp_path):
    archivo = tmp_path / "registros.jsonl"
    generador = GeneradorFalso()

    primero = rr.registrar_consulta(
        "¿Tiene restaurant?", k=2, store=store, generador=generador, origen="simulado"
    )
    segundo = rr.registrar_consulta(
        "¿Tiene WiFi en las habitaciones?", k=2, store=store, generador=generador,
        origen="simulado",
    )
    rr.anotar(primero, archivo)
    rr.anotar(segundo, archivo)

    lineas = archivo.read_text(encoding="utf-8").splitlines()
    assert len(lineas) == 2
    #JSON Lines: cada linea es un objeto completo, no una lista.
    assert [json.loads(linea)["pregunta"] for linea in lineas] == [
        "¿Tiene restaurant?",
        "¿Tiene WiFi en las habitaciones?",
    ]


def test_leer_registros_y_resumen(store, tmp_path):
    archivo = tmp_path / "registros.jsonl"
    generador = GeneradorFalso()

    for k in (3, 6):
        rr.anotar(
            rr.registrar_consulta(
                "¿A que hora es el check-in?", k=k, store=store, generador=generador,
                origen="simulado",
            ),
            archivo,
        )

    registros = rr.leer_registros(archivo)
    informe = rr.resumen(registros)

    assert len(registros) == 2
    assert informe["consultas"] == 2
    assert informe["costo_total_usd"] == pytest.approx(2 * registros[0]["costo_usd"])


def test_resumen_de_lista_vacia_no_divide_por_cero():
    assert rr.resumen([])["consultas"] == 0
    assert rr.resumen([])["costo_total_usd"] == 0.0


def test_el_registro_commiteado_esta_etiquetado():
    registros = rr.leer_registros(RAIZ / "registros_latencia_costo.jsonl")

    assert len(registros) >= 4
    assert all(registro["origen"] in {"real", "simulado"} for registro in registros)
    reales = [registro for registro in registros if registro["origen"] == "real"]
    assert len(reales) >= 3


def test_el_registro_commiteado_tiene_las_claves_de_la_leccion():
    claves = {"timestamp", "pregunta", "k", "tiempos_ms", "tiempo_total_ms", "tokens"}
    for registro in rr.leer_registros(RAIZ / "registros_latencia_costo.jsonl"):
        assert claves <= set(registro)
        assert set(registro["tiempos_ms"]) == {"embed_y_busqueda", "generacion"}


def test_subir_k_aumenta_los_tokens_de_entrada_en_el_registro_real():
    registros = [
        registro
        for registro in rr.leer_registros(RAIZ / "registros_latencia_costo.jsonl")
        if registro["origen"] == "real" and registro["tokens"]
    ]
    por_k = {
        registro["k"]: registro["tokens"]["input_tokens"] for registro in registros
    }

    assert 3 in por_k and 6 in por_k
    assert por_k[6] > por_k[3]

