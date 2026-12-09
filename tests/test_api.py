"""Contrato HTTP del servicio del hotel (CMID 23487 / U3.2-06).

Ejecuta la tabla de ``casos.py`` contra la aplicación con el cliente de pruebas
de FastAPI: sin servidor, sin red y sin cuota. Aquí se comprueba el **contrato**
—el estado de cada caso, el fragmento que debe aparecer y el formato común de
los errores—; la corrida contra el servicio real y contra Gemini está en
``docs/registro_pruebas.md``, generada por ``registrar_pruebas.py``.

``servicio.logica.responder`` se sustituye por una respuesta fija: si la suite
llamara al modelo, cada ejecución gastaría cuota y el resultado dependería de la
redacción que devolviera el modelo ese día. Lo que queda por verificar en cada
caso es el camino HTTP.
"""

import pytest
from fastapi.testclient import TestClient
from langchain_core.documents import Document

from casos import CASOS, ejecutar_caso
from servicio import logica
from servicio.main import app

PREGUNTA_CHECKIN = "¿A qué hora puedo hacer el check-in?"
RESPUESTA_CHECKIN = "El check-in es a partir de las 15:00 [1]."

# La función real, guardada antes de que la fixture ``sin_modelo`` la sustituya:
# el caso del 503 la necesita para llegar al fallo de verdad.
RESPONDER_REAL = logica.responder


@pytest.fixture(scope="module")
def cliente():
    """Cliente de pruebas que devuelve el 500 del handler en vez de relanzarlo."""
    return TestClient(app, raise_server_exceptions=False)


@pytest.fixture(autouse=True)
def sin_modelo(monkeypatch):
    """Sustituye la lógica real por una respuesta fija, sin Gemini ni índice."""

    def falso(pregunta, **kwargs):
        if "traslado" in pregunta:
            return {"respuesta": logica.SIN_RESPUESTA, "fuentes": []}
        return {"respuesta": RESPUESTA_CHECKIN, "fuentes": ["03_horarios.md"]}

    monkeypatch.setattr(logica, "responder", falso)


@pytest.mark.parametrize("caso", CASOS, ids=[caso["id"] for caso in CASOS])
def test_los_casos_de_la_tabla_se_cumplen(cliente, caso):
    """Cada caso de casos.py obtiene su estado y su fragmento esperados."""
    ok, estado, texto = ejecutar_caso(cliente, caso)

    assert estado == caso["estado"], (
        f"{caso['id']} esperaba {caso['estado']} y obtuvo {estado}: {texto[:200]}"
    )
    assert caso["contiene"] in texto, (
        f"{caso['id']} no encontró {caso['contiene']!r} en {texto[:200]}"
    )
    assert ok is True


def test_la_tabla_cubre_validos_e_invalidos():
    """La tabla declara al menos tres casos V- y cinco I- (lo que exige la ficha)."""
    validos = [caso for caso in CASOS if caso["id"].startswith("V-")]
    invalidos = [caso for caso in CASOS if caso["id"].startswith("I-")]

    assert len(validos) >= 3
    assert len(invalidos) >= 5


def test_los_errores_comparten_el_mismo_formato(cliente):
    """422, 404 y 405 responden con codigo y mensaje; el 422 agrega campos."""
    casos = [
        cliente.post("/consulta", json={"pregunta": ""}),
        cliente.get("/documentos/99_inexistente.md"),
        cliente.get("/consulta"),
    ]

    for respuesta in casos:
        assert set(respuesta.json()) >= {"codigo", "mensaje"}
    assert {"campos"} <= set(casos[0].json())


def test_el_error_inesperado_no_filtra_el_detalle(cliente, monkeypatch):
    """Un 500 responde el formato común y no el mensaje de la excepción."""

    def revienta(pregunta, **kwargs):
        raise RuntimeError("clave secreta de la base")

    monkeypatch.setattr(logica, "responder", revienta)

    respuesta = cliente.post("/consulta", json={"pregunta": PREGUNTA_CHECKIN})

    assert respuesta.status_code == 500
    assert respuesta.json()["codigo"] == "error_interno"
    assert "clave secreta" not in respuesta.text


def test_el_catalogo_lista_los_diez_documentos(cliente):
    """GET /documentos devuelve el corpus completo, con título y sección."""
    documentos = cliente.get("/documentos").json()

    assert len(documentos) == 10
    assert {"nombre", "titulo", "seccion"} == set(documentos[0])


class StoreLejano:
    """Índice doble: todo está lejos, como una pregunta fuera del corpus."""

    def similarity_search_with_score(self, pregunta, k=3):
        return [(Document("Habitaciones estandar.", metadata={"fuente": "01_habitaciones.md"}), 0.99)]


class StoreCercano:
    """Índice doble: el primer fragmento se parece lo suficiente."""

    def similarity_search_with_score(self, pregunta, k=3):
        chunk = Document("Check-in a partir de las 15:00.", metadata={"fuente": "03_horarios.md"})
        return [(chunk, 0.42)]


class GeneradorQueNoDebeLlamarse:
    def invoke(self, prompt):
        raise AssertionError("no debía generarse una respuesta")


def test_el_umbral_corta_antes_de_generar():
    """CA-04: sin contexto parecido se responde sin llamar al modelo."""
    datos = logica.responder(
        "¿Tienen servicio de traslado al aeropuerto?",
        store=StoreLejano(),
        generador=GeneradorQueNoDebeLlamarse(),
    )

    assert datos == {"respuesta": logica.SIN_RESPUESTA, "fuentes": []}


class Bloque:
    """Objeto con la forma de una respuesta de LangChain."""

    def __init__(self, content):
        self.content = content


class GeneradorPorBloques:
    """Devuelve el contenido como bloques, que es lo que hace Gemini."""

    def invoke(self, prompt):
        return Bloque([{"type": "text", "text": RESPUESTA_CHECKIN}])


def test_la_respuesta_llega_como_texto_y_con_su_fuente():
    """Los bloques de contenido se normalizan y las fuentes salen de las citas."""
    datos = logica.responder(
        PREGUNTA_CHECKIN, store=StoreCercano(), generador=GeneradorPorBloques()
    )

    assert datos["respuesta"] == RESPUESTA_CHECKIN
    assert datos["fuentes"] == ["03_horarios.md"]


@pytest.mark.parametrize(
    "contenido, esperado",
    [
        ("texto plano", "texto plano"),
        ({"text": "en un diccionario"}, "en un diccionario"),
        ([{"type": "text", "text": "uno"}, {"type": "text", "text": "dos"}], "uno\ndos"),
        ([], ""),
    ],
)
def test_texto_de_normaliza_los_formatos_del_modelo(contenido, esperado):
    """El contrato dice cadena: el contenido se adapta, no se copia con str()."""
    assert logica.texto_de(contenido) == esperado


def test_sin_clave_la_consulta_falla_con_el_contrato_comun(cliente, monkeypatch):
    """LIM-01: sin clave y sin respaldo, /consulta responde 503 y no corta la conexión.

    Antes, la cadena llegaba a ``crear_embeddings``, que lanza ``SystemExit``; la
    API no puede atrapar un ``BaseException`` y la petición se quedaba sin
    respuesta. Ahora ``recuperar`` comprueba la clave y falla con
    ``ModeloNoDisponible``, que el manejador común traduce al mismo contrato
    ``{codigo, mensaje}`` que usan las demás rutas.
    """
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setenv("PERMITIR_RESPALDO", "0")
    monkeypatch.setattr(logica, "responder", RESPONDER_REAL)

    respuesta = cliente.post("/consulta", json={"pregunta": PREGUNTA_CHECKIN})

    assert respuesta.status_code == 503
    cuerpo = respuesta.json()
    assert cuerpo["codigo"] == "modelo_no_disponible"
    assert "GEMINI_API_KEY" in cuerpo["mensaje"]
