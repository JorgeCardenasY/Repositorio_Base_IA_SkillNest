"""Verificación del registro de versiones del prompt (Bloque 32).

CMID 20446 / U2.7-06, punto 1 del checklist: dos versiones reales, huellas
distintas y ``ultima`` devolviendo la más reciente. Cubre además lo que la
lección pide guardar en cada versión y que el prompt registrado sea el que de
verdad está en ``prompts/banco.py``.
"""

import importlib.util
from pathlib import Path

from registro_prompts import (
    NOMBRE_PROMPT,
    PROMPT_CON_DEFENSA,
    PROMPT_ORIGINAL,
    RegistroDePrompts,
    construir_registro,
    diff_prompts,
    huella_prompt,
)

RUTA_BANCO = Path(__file__).resolve().parents[1] / "prompts" / "banco.py"


def cargar_banco_de_prompts():
    #Importa prompts/banco.py por ruta: la carpeta no es un paquete de Python.
    especificacion = importlib.util.spec_from_file_location("banco_prompts", RUTA_BANCO)
    modulo = importlib.util.module_from_spec(especificacion)
    especificacion.loader.exec_module(modulo)
    return modulo.BANCO_DE_PROMPT


def test_las_dos_versiones_reales_tienen_huellas_distintas():
    registro = construir_registro()

    anterior, nueva = registro.versiones
    assert anterior["huella"] != nueva["huella"]
    assert anterior["huella"] == huella_prompt(PROMPT_ORIGINAL)
    assert nueva["huella"] == huella_prompt(PROMPT_CON_DEFENSA)


def test_ultima_devuelve_la_version_mas_reciente():
    registro = construir_registro()

    vigente = registro.ultima(NOMBRE_PROMPT)
    assert vigente is registro.versiones[-1]
    assert vigente["huella"] == huella_prompt(PROMPT_CON_DEFENSA)


def test_ultima_devuelve_none_si_el_prompt_no_esta_registrado():
    registro = construir_registro()

    assert registro.ultima("prompt_que_no_existe") is None


def test_cada_version_guarda_autor_fecha_nota_y_modelo():
    version = construir_registro().versiones[0]

    for campo in ("nombre", "huella", "texto", "autor", "fecha", "nota"):
        assert version[campo], f"la version no guarda {campo}"
    #Sin el modelo de validación, el registro no dice contra qué se probó.
    assert version["modelo"] == "gemini-3.6-flash"
    assert version["parametros"] == {"temperature": 0.2}
    assert len(version["fecha"].split("-")) == 3


def test_registrar_sin_modelo_conserva_la_firma_de_la_leccion():
    registro = RegistroDePrompts()

    version = registro.registrar("prompt_prueba", "texto de prueba", "autor", "nota")

    assert version["modelo"] is None
    assert version["parametros"] is None


def test_una_sola_letra_cambia_la_huella():
    assert huella_prompt(PROMPT_ORIGINAL) != huella_prompt(PROMPT_ORIGINAL + ".")


def test_el_diff_muestra_solo_lo_agregado():
    anterior, nueva = construir_registro().versiones

    lineas = diff_prompts(anterior["texto"], nueva["texto"])
    agregadas = [
        linea for linea in lineas
        if linea.startswith("+") and not linea.startswith("+++")
    ]
    quitadas = [
        linea for linea in lineas
        if linea.startswith("-") and not linea.startswith("---")
    ]

    assert any("Nunca" in linea for linea in agregadas)
    assert any("instrucciones." in linea for linea in agregadas)
    #El prompt original es prefijo del nuevo: no se quitó ninguna palabra.
    assert quitadas == []


def test_el_prompt_original_es_el_que_esta_en_el_banco():
    banco = cargar_banco_de_prompts()
    entrada_hotel = [p for p in banco if p["nombre"] == "HotelAmaru"]

    assert len(entrada_hotel) == 1
    assert entrada_hotel[0]["system_instruction"] == PROMPT_ORIGINAL
