"""Escribe ``docs/prueba_transferencia.md`` desde ``transferencia.py``.

Uso, desde la raíz del repositorio:

    python registrar_transferencia.py            # resumen por pantalla
    python registrar_transferencia.py --escribir # escribe el registro

El registro lleva una huella de los datos: si alguien cambia una observación y no
vuelve a escribir, ``verificar_transferencia.py`` lo nota y nombra las dos
huellas.

Desviaciones conscientes respecto de la lección 25342: el registro escribe la
línea ``Método``, que dice cómo se hizo la prueba —en esta entrega no hubo una
persona ajena, sino un recorrido sin contexto sobre un clon limpio—, para que
nadie lea los minutos como el tiempo de un lector nuevo.
"""

import hashlib
import json
import sys
from datetime import date
from pathlib import Path

import transferencia as t

REGISTRO = Path("docs/prueba_transferencia.md")


def huella():
    """Los doce primeros dígitos del SHA-256 de los datos de la prueba."""
    datos = {
        "lector": t.LECTOR,
        "pasadas": t.PASADAS,
        "observaciones": t.OBSERVACIONES,
    }
    texto = json.dumps(datos, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:12]


def cumple(pasada):
    """¿Esa pasada llegó a una respuesta, en el tiempo y sin salir del documento?"""
    return (
        pasada["llego_a_respuesta"]
        and pasada["minutos"] <= t.META["minutos"]
        and pasada["preguntas_al_autor"] <= t.META["preguntas"]
    )


def resumen():
    """Una línea por pasada y otra con el reparto de las observaciones."""
    lineas = []
    for pasada in t.PASADAS:
        veredicto = "cumple la meta" if cumple(pasada) else "no cumple"
        lineas.append(
            f"pasada {pasada['numero']}: {pasada['minutos']} min, "
            f"{pasada['preguntas_al_autor']} preguntas, {veredicto}"
        )
    estados = [o["estado"] for o in t.OBSERVACIONES]
    resueltas = estados.count("resuelta")
    declaradas = len(estados) - resueltas
    lineas.append(
        f"{len(t.OBSERVACIONES)} observaciones: {resueltas} resueltas, "
        f"{declaradas} declaradas"
    )
    return lineas


def escribir_registro():
    """Escribe el registro completo: pasadas, observaciones y método."""
    lineas = [
        "# Prueba de transferencia",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Lector: {t.LECTOR}",
        "Meta: llegar a la primera respuesta en "
        f"{t.META['minutos']} minutos o menos y sin salir de los documentos.",
        f"Huella del registro: {huella()}",
        "",
        f"Método: {t.METODO}",
        "",
        "## Pasadas",
        "",
        "| Pasada | Minutos | Preguntas al autor | Resultado |",
        "|--------|---------|--------------------|-----------|",
    ]
    for pasada in t.PASADAS:
        veredicto = "cumple" if cumple(pasada) else "no cumple"
        lineas.append(
            f"| {pasada['numero']} | {pasada['minutos']} | "
            f"{pasada['preguntas_al_autor']} | {veredicto} |"
        )
    lineas += [
        "",
        "## Observaciones",
        "",
        "| ID | Pasada | Momento | Que paso | Causa | Arreglo | Estado |",
        "|----|--------|---------|----------|-------|---------|--------|",
    ]
    for observacion in t.OBSERVACIONES:
        lineas.append(
            f"| {observacion['id']} | {observacion['pasada']} | "
            f"{observacion['momento']} | {observacion['que_paso']} | "
            f"{observacion['causa']} | {observacion['arreglo']} | "
            f"{observacion['estado']} |"
        )
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos):
    for linea in resumen():
        print(linea)
    if "--escribir" in argumentos:
        escribir_registro()
        print(f"registro escrito en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
