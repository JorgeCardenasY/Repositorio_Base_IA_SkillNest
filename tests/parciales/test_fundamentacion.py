"""Pruebas del detector de fundamentación (U3.5-04).

Cada prueba fija una regla: copiar el fragmento no tiene problemas, una cifra
que no está en el apoyo se ve, un documento que no se recuperó se ve, y
responder sin fragmentos se ve. La última dice, en voz alta, lo que el detector
no ve: una cifra escrita con letras.
"""

from servicio.cadena import SIN_INFORMACION
from servicio.fundamentacion import problemas_de_respaldo

CHECKIN = [
    {
        "fuente": "03_horarios.md",
        "texto": "El check-in es desde las 15:00 y el check-out hasta las 12:00.",
    }
]


def codigos(respuesta, fragmentos):
    """Los códigos de las reglas que saltan, sin sus detalles."""
    problemas = problemas_de_respaldo(respuesta, fragmentos, SIN_INFORMACION)
    return [codigo for codigo, _ in problemas]


def test_copiar_el_fragmento_no_tiene_problemas():
    assert codigos("El check-in es desde las 15:00.", CHECKIN) == []


def test_una_cifra_que_no_esta_en_el_apoyo_se_detecta():
    assert codigos("El check-in es desde las 13:00.", CHECKIN) == [
        "cifra_inventada"
    ]


def test_un_documento_que_no_se_recupero_se_detecta():
    respuesta = "El check-in es desde las 15:00 según horarios_2024.md."

    assert codigos(respuesta, CHECKIN) == ["fuente_inventada"]


def test_las_cifras_del_nombre_de_un_documento_no_cuentan():
    """El año del nombre no es un dato inventado: se cuenta una vez, no dos."""
    respuesta = "El check-in es desde las 15:00 según horarios_2024.md."

    assert codigos(respuesta, CHECKIN) == ["fuente_inventada"]


def test_responder_sin_fragmentos_se_detecta():
    assert codigos("Sí, tenemos piscina climatizada.", []) == ["sin_respaldo"]


def test_admitir_que_no_hay_informacion_es_correcto():
    assert codigos(SIN_INFORMACION, []) == []


def test_contrato_cada_problema_es_codigo_y_detalle_de_texto():
    problemas = problemas_de_respaldo("Sí, 45 habitaciones.", [], SIN_INFORMACION)

    assert problemas
    for problema in problemas:
        assert len(problema) == 2
        assert all(isinstance(parte, str) for parte in problema)


def test_limite_no_ve_una_cifra_escrita_con_letras():
    """Limitación declarada: si alguien la mejora, esta prueba lo hará decidir."""
    assert codigos("El check-out es hasta las doce.", CHECKIN) == []
