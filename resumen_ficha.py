"""Imprime los hechos objetivos de la ficha antes de opinar (U3.1-05).

No juzga ni aprueba: muestra cuántos requerimientos hay, qué imprescindibles y
RNF se quedaron sin criterio, cuántas horas suman los hitos contra el tope y
qué criterios o hitos quedaron sueltos. El juicio lo hace la revisión cruzada
del Bloque 34, con la pauta de cinco criterios.

El tope de horas es ``disponibles - margen``: el margen no se planifica, se
aparta para imprevistos.

Uso:
    python resumen_ficha.py
"""

import os
import sys

from ficha_datos import RUTA, cargar

# Etiqueta que se imprime cuando una lista está vacía.
NINGUNO = "ninguno"


def lista(elementos):
    """Une una lista para imprimirla, o devuelve 'ninguno' si está vacía."""
    return ", ".join(elementos) if elementos else NINGUNO


def resumen(ficha):
    """Imprime el resumen y devuelve los conteos principales."""
    rf, rnf, cajones = ficha["rf"], ficha["rnf"], ficha["cajones"]
    con_criterio = {r for c in ficha["criterios"] for r in c["cubre"]}
    probados = {c for h in ficha["hitos"] for c in h["criterios"]}
    ids_criterios = {c["id"] for c in ficha["criterios"]}
    exigidos = cajones["Imprescindible"] + list(rnf)

    print(f"RF: {len(rf)} | RNF: {len(rnf)}")
    print(
        f"Alcance: imprescindibles {len(cajones['Imprescindible'])}, "
        f"deseables {len(cajones['Deseable'])}, "
        f"fuera de alcance {len(cajones['Fuera de alcance'])}"
    )
    print(f"Criterios de aceptacion: {len(ficha['criterios'])}")
    print(
        "Imprescindibles y RNF sin criterio:",
        lista([r for r in exigidos if r not in con_criterio]),
    )
    total = sum(h["horas"] for h in ficha["hitos"])
    disponibles, margen = ficha["disponibles"], ficha["margen"]
    linea = f"Hitos: {len(ficha['hitos'])}"
    linea += f" | Horas planificadas: {total:.1f} h"
    if disponibles is not None and margen is not None:
        tope = disponibles - margen
        linea += f" de {tope:.1f} h posibles"
        linea += f" ({disponibles:.1f} h menos {margen:.1f} h de margen)"
    print(linea)
    print(
        "Criterios que ningun hito comprueba:",
        lista(sorted(ids_criterios - probados)),
    )
    print(
        "Hitos sin criterio:",
        lista([h["id"] for h in ficha["hitos"] if not h["criterios"]]),
    )
    return {
        "rf": len(rf),
        "rnf": len(rnf),
        "criterios": len(ficha["criterios"]),
        "hitos": len(ficha["hitos"]),
        "horas": total,
        "sin_criterio": [r for r in exigidos if r not in con_criterio],
    }


def main():
    """Comprueba que la ficha exista y muestra el resumen."""
    if not os.path.exists(RUTA):
        sys.exit(f"No existe {RUTA}. Ejecuta el script desde la raiz.")
    resumen(cargar())


if __name__ == "__main__":
    main()
