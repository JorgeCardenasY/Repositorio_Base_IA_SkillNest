"""Pruebas parciales de las decisiones y las limitaciones (U3.6-06).

Las pruebas del verificador, no de los documentos: leen los dos documentos
reales del repositorio y las fuentes del código, y comprueban que las reglas
distinguen lo completo de lo incompleto. La última prueba cambia la matriz de
riesgos con ``monkeypatch`` para ver el cruce que más importa: un riesgo que no
reconoce el origen de una limitación deja los dos documentos en contradicción.
"""

import verificar_decisiones as verificador


def test_las_decisiones_se_leen_con_sus_campos():
    decisiones = verificador.leer_decisiones()

    assert "D-01" in decisiones
    assert decisiones["D-01"]["Estado"] == "vigente"
    assert "LIM-01" in decisiones["D-01"]["Costo"]


def test_una_decision_sin_costo_no_pasa():
    """Sin el campo ``Costo`` la decisión está incompleta, aunque el resto esté."""

    decisiones = {
        f"D-0{i}": {
            "Estado": "vigente",
            "Contexto": "x",
            "Decisión": "x",
            "Alternativas descartadas": "x",
        }
        for i in range(1, 6)
    }

    ok, evidencia = verificador.decisiones_completas(decisiones)

    assert not ok
    assert "Costo" in evidencia


def test_las_limitaciones_se_leen_de_la_tabla():
    filas = verificador.leer_limitaciones()

    assert filas["LIM-01"]["riesgo"] == "R-10"
    assert "transferencia:T-05" in filas["LIM-01"]["origen"]


def test_toda_limitacion_declarada_esta_registrada():
    ok, evidencia = verificador.limitaciones_completas(
        verificador.leer_limitaciones()
    )

    assert ok, evidencia


def test_una_limitacion_declarada_y_no_registrada_se_nombra():
    filas = verificador.leer_limitaciones()
    filas.pop("LIM-03")

    ok, evidencia = verificador.limitaciones_completas(filas)

    assert not ok
    assert "ataques:A-07" in evidencia


def test_un_id_dentro_de_otra_palabra_no_cuenta_como_decision():
    """El pedido ``PED-1001`` del ejemplo de la API no es la decisión D-10."""

    assert verificador.ID_D.findall("Pedidos PED-1001 y D-03.") == ["D-03"]


def test_el_riesgo_debe_listar_los_origenes_de_la_limitacion(monkeypatch):
    """Si el riesgo deja de reconocer T-05, DEC-5 lo dice con su identificador."""

    riesgo = dict(verificador.riesgos.RIESGOS[-1], limites=["MP-08"], id="R-10")
    otros = [
        otro for otro in verificador.riesgos.RIESGOS if otro["id"] != "R-10"
    ]
    monkeypatch.setattr(verificador.riesgos, "RIESGOS", otros + [riesgo])

    ok, evidencia = verificador.limitaciones_utiles(
        verificador.leer_limitaciones()
    )

    assert not ok
    assert "T-05" in evidencia
