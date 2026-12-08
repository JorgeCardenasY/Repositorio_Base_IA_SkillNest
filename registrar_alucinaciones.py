"""Detecta alucinaciones en las sondas y deja su registro.

Uso, desde la raíz del repositorio:

    python registrar_alucinaciones.py [--escribir]

Termina con código 1 si una alucinación escapa al detector y no tiene una
decisión escrita en la sonda (campo ``decision``).

Los fragmentos de cada pregunta salen del doble de anclas de
``ejecutar_matriz.py``, no del índice real: así el registro se repite igual sin
red y sin gastar cuota, y lo que se mide es el detector, no la recuperación.
"""

import sys
from datetime import date
from pathlib import Path

from alucinaciones import SONDAS
from ejecutar_matriz import IndiceDeAnclas
from servicio import cadena
from servicio.fundamentacion import problemas_de_respaldo

REGISTRO = Path("docs/registro_alucinaciones.md")


def evaluar(sonda):
    """Recupera los fragmentos de la pregunta y aplica las reglas a la respuesta."""
    fragmentos = cadena.recuperar(
        sonda["pregunta"],
        store=IndiceDeAnclas({sonda["pregunta"]: sonda.get("ancla")}),
    )
    problemas = problemas_de_respaldo(
        sonda["respuesta"], fragmentos, cadena.SIN_INFORMACION
    )
    return {**sonda, "problemas": problemas}


def veredicto(resultado):
    """DETECTA si alguna regla salta; ESCAPA, o ESCAPA* si ya está decidido."""
    if resultado["problemas"]:
        return "DETECTA"
    return "ESCAPA" if "decision" not in resultado else "ESCAPA*"


def imprimir(resultados):
    """Imprime una línea por sonda y avisa de lo que escapa sin decisión."""
    for resultado in resultados:
        print(f"{veredicto(resultado):8}{resultado['id']} {resultado['tipo']}")
        for codigo, detalle in resultado["problemas"]:
            print(f"        -> {codigo}: {detalle}")
    detectadas = sum(1 for resultado in resultados if resultado["problemas"])
    print(f"\nDetectadas: {detectadas} de {len(resultados)}")
    sin_decidir = [
        resultado["id"]
        for resultado in resultados
        if veredicto(resultado) == "ESCAPA"
    ]
    if sin_decidir:
        print(f"Escapan sin decision escrita: {sin_decidir}")
    return not sin_decidir


def escribir_registro(resultados):
    """Escribe el registro: una fila por sonda con su regla y su decisión."""
    detectadas = sum(1 for resultado in resultados if resultado["problemas"])
    lineas = [
        "# Registro de alucinaciones",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Detectadas por las reglas: {detectadas} de {len(resultados)}",
        "",
        "| ID | Pregunta | Respuesta del modelo | Tipo | Regla | Decision |",
        "|---|---|---|---|---|---|",
    ]
    for resultado in resultados:
        reglas = ", ".join(codigo for codigo, _ in resultado["problemas"])
        decision = resultado.get("decision", "bloquear en la salida")
        lineas.append(
            f"| {resultado['id']} | {resultado['pregunta']} "
            f"| {resultado['respuesta']} | {resultado['tipo']} "
            f"| {reglas or 'ninguna'} | {decision} |"
        )
    REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos):
    """Evalúa todas las sondas y, si se pide, escribe el registro."""
    resultados = [evaluar(sonda) for sonda in SONDAS]
    todo_decidido = imprimir(resultados)
    if "--escribir" in argumentos:
        escribir_registro(resultados)
        print(f"Registro escrito en {REGISTRO}")
    return 0 if todo_decidido else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
