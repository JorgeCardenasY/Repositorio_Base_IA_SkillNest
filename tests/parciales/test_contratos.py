"""Pruebas de las guardias de contrato (U3.4-02).

Comprueban que un campo con otro nombre se rechaza nombrando al componente, que
el mensaje no incluye el valor recibido, y que la cadena rechaza tanto un
recuperador con otro contrato como un modelo que devuelve un objeto en lugar de
un texto. Ninguna usa red, clave ni contenedores.
"""

import asyncio
from types import SimpleNamespace

import pytest

from servicio import cadena, errores
from servicio.contratos import ContratoIncumplido, Fragmento, exigir
from tests.parciales.conftest import (
    CHECKIN,
    CHECKIN_FUENTE,
    DISTANCIA_CERCANA,
    StoreFijo,
    documento,
)

PREGUNTA = "¿A qué hora puedo hacer el check-in?"


class ModeloQueDevuelveUnObjeto:
    """Devuelve la respuesta envuelta en un objeto, no como texto."""

    def generar(self, prompt):
        return {"respuesta": "El check-in es a partir de las 15:00."}


def test_un_fragmento_correcto_cumple_el_contrato():
    exigir(
        list[Fragmento],
        [{"fuente": CHECKIN_FUENTE, "texto": CHECKIN}],
        "recuperar",
    )


def test_un_campo_con_otro_nombre_nombra_al_componente():
    with pytest.raises(ContratoIncumplido) as error:
        exigir(
            list[Fragmento],
            [{"fuente": CHECKIN_FUENTE, "contenido": CHECKIN}],
            "recuperar",
        )

    mensaje = str(error.value)
    assert mensaje.startswith("recuperar no cumple su contrato")
    assert "0.texto: Field required" in mensaje
    assert "0.contenido: Extra inputs are not permitted" in mensaje


def test_el_mensaje_no_incluye_el_contenido_recibido():
    """El log del servidor no es lugar para el dato del usuario."""
    with pytest.raises(ContratoIncumplido) as error:
        exigir(
            list[Fragmento],
            [{"fuente": CHECKIN_FUENTE, "contenido": "SECRETO"}],
            "recuperar",
        )

    assert "SECRETO" not in str(error.value)


def test_la_cadena_rechaza_un_recuperador_con_otro_contrato(monkeypatch):
    monkeypatch.setattr(
        cadena, "recuperar", lambda *args, **kwargs: [{"contenido": "x"}]
    )

    with pytest.raises(ContratoIncumplido) as error:
        cadena.ejecutar(PREGUNTA, modelo=cadena.ModeloSimulado())

    assert "recuperar" in str(error.value)


def test_la_cadena_rechaza_un_modelo_que_devuelve_un_objeto():
    store = StoreFijo(pares=[(documento(CHECKIN, CHECKIN_FUENTE), DISTANCIA_CERCANA)])

    with pytest.raises(ContratoIncumplido) as error:
        cadena.ejecutar(PREGUNTA, modelo=ModeloQueDevuelveUnObjeto(), store=store)

    assert "generar" in str(error.value)


def test_el_manejador_registra_el_detalle_del_contrato(caplog):
    """El 500 sigue siendo genérico para el cliente; el log dice qué pasó."""
    request = SimpleNamespace(method="POST", url=SimpleNamespace(path="/consulta"))

    with caplog.at_level("ERROR", logger="servicio"):
        respuesta = asyncio.run(
            errores.error_interno(
                request,
                ContratoIncumplido(
                    "recuperar no cumple su contrato: 0.texto: Field required"
                ),
            )
        )

    assert respuesta.status_code == 500
    assert "recuperar no cumple su contrato" in caplog.text
