"""Forma de la tabla de escenarios de extremo a extremo (U3.4-04).

No ejecuta la composición: comprueba que los escenarios son datos completos y
variados antes de gastar una corrida. La ejecución real la hace
``ejecutar_escenarios.py`` contra los contenedores.
"""

from escenarios import ESCENARIOS

OBLIGATORIAS = {"id", "categoria", "descripcion", "pregunta", "estado", "contiene"}


def test_hay_al_menos_diez_escenarios():
    """Una tabla corta deja categorías sin cubrir."""
    assert len(ESCENARIOS) >= 10


def test_cada_escenario_tiene_las_claves_obligatorias():
    for escenario in ESCENARIOS:
        assert OBLIGATORIAS <= set(escenario)


def test_los_identificadores_no_se_repiten():
    identificadores = [escenario["id"] for escenario in ESCENARIOS]

    assert len(identificadores) == len(set(identificadores))


def test_hay_al_menos_cuatro_categorias():
    categorias = {escenario["categoria"] for escenario in ESCENARIOS}

    assert len(categorias) >= 4


def test_los_escenarios_con_respuesta_declaran_sus_fuentes():
    """Un 200 cita documentos; un error no, porque no consultó el corpus."""
    for escenario in ESCENARIOS:
        if escenario["estado"] == 200:
            assert isinstance(escenario.get("fuentes"), list)
        else:
            assert "fuentes" not in escenario


def test_los_escenarios_de_error_esperan_el_codigo_del_contrato():
    errores = [e for e in ESCENARIOS if e["categoria"] == "error esperado"]

    assert errores
    for escenario in errores:
        assert escenario["estado"] == 422
        assert "entrada_invalida" in escenario["contiene"]
