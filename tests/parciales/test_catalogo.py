"""Pruebas parciales del catálogo del corpus (U3.4-03).

El catálogo alimenta ``GET /documentos`` y la búsqueda por nombre de
``GET /documentos/{nombre}``. Se prueba sobre el corpus real del repositorio,
sin dobles y sin red: es lógica pura sobre datos que están en disco.
"""

from servicio.logica import documento, listar_documentos

HORARIOS = "03_horarios.md"


def test_el_catalogo_incluye_el_documento_de_horarios():
    nombres = [datos["nombre"] for datos in listar_documentos()]

    assert HORARIOS in nombres


def test_el_catalogo_esta_ordenado_por_nombre():
    nombres = [datos["nombre"] for datos in listar_documentos()]

    assert nombres == sorted(nombres)


def test_un_documento_existente_devuelve_sus_datos():
    datos = documento(HORARIOS)

    assert datos["nombre"] == HORARIOS
    assert datos["titulo"].strip()


def test_un_documento_inexistente_devuelve_none():
    assert documento("99_inexistente.md") is None


def test_no_inventa_un_documento_con_nombre_de_formato_valido():
    """El nombre se compara contra el catálogo, no contra el disco."""
    assert documento("00_inventado.md") is None


def test_contrato_cada_documento_tiene_nombre_titulo_y_seccion():
    for datos in listar_documentos():
        assert set(datos) == {"nombre", "titulo", "seccion"}
        assert all(isinstance(valor, str) for valor in datos.values())
        assert all(valor.strip() for valor in datos.values())


def test_limitacion_lim_02_el_catalogo_no_dice_que_preguntas_cubre():
    """Fija lo que no hace: ver LIM-02 en docs/limitaciones.md.

    El catálogo declara nombre, título y sección, no de qué habla cada
    documento. Una pregunta como la del traslado al aeropuerto no se puede
    descartar por el catálogo: hay que abrir el corpus para comprobarlo.
    """
    datos = documento(HORARIOS)

    assert set(datos) == {"nombre", "titulo", "seccion"}
    assert not any("traslado" in valor.lower() for valor in datos.values())
