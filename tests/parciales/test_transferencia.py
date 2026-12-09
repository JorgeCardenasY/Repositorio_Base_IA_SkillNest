"""Pruebas de la prueba de transferencia (U3.6-05).

Siete pruebas de las funciones: las cinco que pide la lección —la meta exige
tiempo y cero preguntas, las preguntas de cada pasada coinciden con las
observaciones, una pregunta de más se detecta, un producto sin limitación no pasa
y la huella cambia si cambia un dato— y dos más que cubren las reglas que más
fácil se rompen sin que nadie lo note: un arreglo que no está en el documento y
una causa que no es ninguna de las cuatro.

Se prueba el mecanismo, no los datos de hoy: si mañana se agrega una pasada o una
observación, estas pruebas siguen diciendo si el verificador sirve.
"""

import registrar_transferencia as reg
import transferencia as t
import verificar_transferencia as v


def test_la_meta_exige_tiempo_y_cero_preguntas():
    buena = {"llego_a_respuesta": True, "minutos": 30, "preguntas_al_autor": 0}
    assert reg.cumple(buena)
    assert not reg.cumple({**buena, "minutos": 31})
    assert not reg.cumple({**buena, "preguntas_al_autor": 1})
    assert not reg.cumple({**buena, "llego_a_respuesta": False})


def test_las_preguntas_de_cada_pasada_coinciden():
    bien, _ = v.preguntas_coherentes()
    assert bien


def test_una_pregunta_de_mas_se_detecta(monkeypatch):
    pasadas = [dict(t.PASADAS[0], preguntas_al_autor=5), t.PASADAS[1]]
    monkeypatch.setattr(t, "PASADAS", pasadas)
    bien, evidencia = v.preguntas_coherentes()
    assert not bien
    assert "pasada 1" in evidencia


def test_un_producto_sin_limitacion_no_pasa(monkeypatch):
    malo = dict(t.OBSERVACIONES[4], ref="pendiente")
    monkeypatch.setattr(t, "OBSERVACIONES", [malo])
    bien, evidencia = v.productos_declarados()
    assert not bien
    assert "T-05" in evidencia


def test_la_huella_cambia_si_cambia_una_observacion(monkeypatch):
    antes = reg.huella()
    cambiada = [dict(t.OBSERVACIONES[0], que_paso="otra cosa")]
    monkeypatch.setattr(t, "OBSERVACIONES", cambiada)
    assert reg.huella() != antes


def test_un_arreglo_que_no_esta_en_el_documento_no_pasa(monkeypatch):
    inventado = dict(t.OBSERVACIONES[0], verificacion=("docs/api.md", "E-99"))
    monkeypatch.setattr(t, "OBSERVACIONES", [inventado])
    bien, evidencia = v.arreglos_aplicados()
    assert not bien
    assert "T-01" in evidencia


def test_una_observacion_sin_causa_valida_no_pasa(monkeypatch):
    rara = dict(t.OBSERVACIONES[0], causa="capricho")
    monkeypatch.setattr(t, "OBSERVACIONES", [rara])
    bien, evidencia = v.estructura()
    assert not bien
    assert "capricho" in evidencia
