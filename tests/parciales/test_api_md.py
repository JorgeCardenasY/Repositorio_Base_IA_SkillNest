"""Pruebas del generador de la referencia de la API (U3.6-04).

Las funciones del generador se prueban solas: la forma de un ``curl``, el resumen
de una regla, la asociación de una ruta con su plantilla y los dos modos de
``main``. Solo la prueba de cobertura mira el contrato de verdad, porque lo que
vigila es que ninguna operación quede sin ejemplo.

El documento se escribe en ``tmp_path`` y se compara ahí: estas pruebas no tocan
``docs/api.md`` ni dependen de que esté generado.
"""

import pytest

import generar_api_md as g


def test_curl_de_un_get():
    ej = {"metodo": "GET", "ruta": "/salud"}
    assert g.curl(ej) == "curl -s http://127.0.0.1:8000/salud"


def test_curl_de_un_post_lleva_cabecera_y_cuerpo():
    ej = {"metodo": "POST", "ruta": "/consulta", "json": {"pregunta": "hola"}}
    orden = g.curl(ej)
    assert "Content-Type: application/json" in orden
    assert '{"pregunta": "hola"}' in orden


def test_regla_resume_longitud_y_formato():
    assert g.regla({"minLength": 3, "maxLength": 500}) == "3 a 500 caracteres"
    assert "documentos" not in g.regla({"pattern": r"^\d{2}_[a-z_]+\.md$"})
    assert g.regla({"pattern": r"^\d{2}_[a-z_]+\.md$"}).startswith("formato `")
    assert g.regla({}) == "sin restriccion"


def test_los_documentos_se_documentan_bajo_su_plantilla():
    assert g.ruta_de("/documentos/03_horarios.md") == "/documentos/{nombre}"
    assert g.ruta_de("/documentos") == "/documentos"
    assert g.ruta_de("/salud") == "/salud"


def test_comprobar_detecta_un_documento_viejo(tmp_path, monkeypatch):
    viejo = tmp_path / "api.md"
    viejo.write_text("# otra cosa", encoding="utf-8")
    monkeypatch.setattr(g, "SALIDA", viejo)
    assert g.main(["--comprobar"]) == 1


def test_comprobar_acepta_el_documento_nuevo(tmp_path, monkeypatch):
    nuevo = tmp_path / "api.md"
    monkeypatch.setattr(g, "SALIDA", nuevo)
    assert g.main([]) == 0
    assert g.main(["--comprobar"]) == 0


def test_comprobar_avisa_cuando_el_documento_no_existe(tmp_path, monkeypatch, capsys):
    falta = tmp_path / "api.md"
    monkeypatch.setattr(g, "SALIDA", falta)
    assert g.main(["--comprobar"]) == 1
    assert "no existe" in capsys.readouterr().out


def test_todas_las_operaciones_tienen_ejemplos():
    assert g.sin_ejemplos(g.app.openapi()) == []


def test_una_operacion_sin_ejemplos_se_nombra(monkeypatch):
    monkeypatch.setattr(g, "EJEMPLOS", g.EJEMPLOS[:2])
    faltan = g.sin_ejemplos(g.app.openapi())
    assert "POST /consulta" in faltan


def test_el_documento_documenta_las_cuatro_operaciones():
    texto = g.documento()
    for ruta in ("## GET /salud", "## POST /consulta", "## GET /documentos"):
        assert ruta in texto
    assert "## GET /documentos/{nombre}" in texto
    assert "## Formato de los errores" in texto
    assert "No se edita a mano" in texto


@pytest.mark.parametrize("estado", ["200", "404", "422"])
def test_cada_ejemplo_lleva_su_estado_real(estado):
    texto = g.documento()
    assert f"Respuesta: estado **{estado}**." in texto
