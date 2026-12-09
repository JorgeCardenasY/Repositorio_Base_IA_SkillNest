"""Pruebas del verificador del README (U3.6-03).

Cada regla devuelve dos cosas, si se cumple y la evidencia, así que se prueban
con textos escritos a mano: sin leer el README real, sin ejecutar la suite y
sin tocar el proyecto. Las siete pruebas que pide la lección están aquí; las
tres últimas cubren lo que este repositorio añadió al verificador, que es lo
que más fácil se rompe sin que nadie lo note: la ruta por nombre único, el
ambiguo y la bitácora que queda fuera de la revisión.

Se prueban los fallos, no solo los aciertos. Una regla que aprueba un README
vacío no comprueba nada, y es lo que ``test_sin_rutas_no_pasa_en_vacio``
vigila.
"""

import verificar_readme as v

BASE = """# Proyecto

## Requisitos

x
## Instalación

x
## Configuración

x
## Cómo arrancar

x
## Cómo comprobar

x
## Pruebas

x
## Decisiones técnicas

x
## Limitaciones

x
## Estructura del repositorio

x
## Problemas frecuentes

x
"""


def test_secciones_completas_pasan():
    ok, _ = v.secciones_presentes(BASE)
    assert ok


def test_secciones_dice_cuales_faltan():
    texto = BASE.replace("## Decisiones técnicas\n\nx\n", "")
    ok, evidencia = v.secciones_presentes(texto)
    assert not ok
    assert "Decisiones" in evidencia


def test_normal_ignora_tildes_y_mayusculas():
    assert v.normal("Cómo ARRANCAR") == "como arrancar"


def test_ruta_inexistente_se_nombra():
    ok, evidencia = v.rutas_validas("Mira `docs/no_existe.md`.")
    assert not ok
    assert "docs/no_existe.md" in evidencia


def test_sin_rutas_no_pasa_en_vacio():
    ok, _ = v.rutas_validas("Sin nada que citar.")
    assert not ok


def test_comando_a_archivo_inexistente_falla():
    ok, evidencia = v.comandos_validos("```\npython no_existe.py\n```")
    assert not ok
    assert "no_existe.py" in evidencia


def test_secreto_en_el_readme_se_detecta():
    ok, _ = v.sin_secretos("GEMINI_API_KEY=abcdefgh1234")
    assert not ok


def test_nombre_de_fichero_unico_cuenta_como_ruta():
    """``esquemas.py`` es una cita legítima: solo existe en servicio/."""
    ok, evidencia = v.rutas_validas("Mira `esquemas.py`.")
    assert ok
    assert "nombre unico" in evidencia


def test_nombre_ambiguo_se_nombra():
    """Hay dos main.py; el README tiene que decir de cuál habla."""
    ok, evidencia = v.rutas_validas("Mira `main.py`.")
    assert not ok
    assert "ambiguo" in evidencia
    assert "servicio/main.py" in evidencia


def test_bitacora_no_se_revisa():
    """La bitácora cuenta lo que se retiró: sus rutas no se comprueban."""
    texto = (
        "## Estructura\n\nMira `servicio/main.py`.\n\n"
        "## Bitácora — Registro del ensayo\n\n"
        "Se retiró `docs/no_existe.md`.\n"
    )
    ok, _ = v.rutas_validas(texto)
    assert ok
