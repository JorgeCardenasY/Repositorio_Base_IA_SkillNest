"""Presupuesto de alcance del asistente del Hotel Amaru (U3.1-02, Bloque 33).

La pregunta que responde es una sola: de todo lo que el hotel quiere, qué cabe
en las horas que quedan. Las cuatro reglas de la lección viven en el código:

- lo que nunca hiciste cuesta más, y por eso ``FACTOR_NOVEDAD``;
- lo que depende de datos o sistemas reales queda fuera sin mirar su tamaño;
- el MVP se arma por capas obligatorias, no por gusto;
- del total disponible se descuenta la reserva de pruebas y documentación y el
  margen de imprevistos **antes** de repartir horas.

La lista de funcionalidades es la del proyecto real de este repositorio, no un
ejemplo genérico: el endpoint de consulta, las citas del corpus del hotel, el
contenedor y la medición de latencia se construyen en las unidades siguientes;
el PMS real del hotel no está y no puede estar.

Uso:
    python presupuesto_alcance.py
    python presupuesto_alcance.py --horas 16
"""

from __future__ import annotations

import argparse

# Horas de laboratorio y evidencia que quedan en el módulo.
HORAS_DISPONIBLES = 20
# Parte reservada para pruebas, documentación y ensayo de la defensa.
RESERVA_PRUEBAS_DOCS = 0.30
# Parte reservada para imprevistos: no se usa para construir.
MARGEN_IMPRESOS = 0.20
# Una tecnología que nunca se usó cuesta una vez y media lo que parece.
FACTOR_NOVEDAD = 1.5
# Sin estas tres capas el servicio no es entregable, valga lo que valga.
CAPAS_OBLIGATORIAS = {"api", "rag", "contenedor"}

# Estimaciones en horas ideales; ``horas_reales`` aplica el factor de novedad.
# ``sistema_real`` marca lo que necesita datos del hotel que no tenemos.
FUNCIONALIDADES = [
    {"id": "RF-01", "horas": 2, "capa": "api",
     "nombre": "Endpoint de consulta con respuesta y fuentes",
     "tipo": "imprescindible", "novedad": True, "sistema_real": False},
    {"id": "RF-02", "horas": 2, "capa": "rag",
     "nombre": "Respuestas citadas desde el indice persistido del corpus",
     "tipo": "imprescindible", "novedad": False, "sistema_real": False},
    {"id": "RNF-01", "horas": 1, "capa": "api",
     "nombre": "Latencia y costo medidos por etapa de la consulta",
     "tipo": "imprescindible", "novedad": False, "sistema_real": False},
    {"id": "RNF-02", "horas": 1, "capa": "rag",
     "nombre": "Evaluacion de la recuperacion con precision y recall",
     "tipo": "imprescindible", "novedad": False, "sistema_real": False},
    {"id": "RNF-03", "horas": 2, "capa": "contenedor",
     "nombre": "Servicio empaquetado que levanta con un comando",
     "tipo": "imprescindible", "novedad": True, "sistema_real": False},
    {"id": "RF-03", "horas": 3, "capa": "otra",
     "nombre": "Respuestas en español e ingles",
     "tipo": "deseable", "novedad": True, "sistema_real": False},
    {"id": "RF-04", "horas": 2, "capa": "otra",
     "nombre": "Derivacion a recepcion para huespedes con reserva",
     "tipo": "deseable", "novedad": False, "sistema_real": False},
    {"id": "RF-05", "horas": 16, "capa": "otra",
     "nombre": "Integracion con el PMS real del hotel",
     "tipo": "imprescindible", "novedad": True, "sistema_real": True},
    {"id": "RF-06", "horas": 8, "capa": "otra",
     "nombre": "Panel web de metricas con graficos",
     "tipo": "deseable", "novedad": True, "sistema_real": False},
]


def horas_reales(funcionalidad):
    """Horas estimadas corregidas por el factor de novedad."""
    factor = FACTOR_NOVEDAD if funcionalidad["novedad"] else 1.0
    return funcionalidad["horas"] * factor


def presupuesto(horas_disponibles=HORAS_DISPONIBLES):
    """Horas que de verdad se pueden repartir entre funcionalidades.

    Es el total menos la reserva de pruebas y documentación y el margen de
    imprevistos: las dos cosas se apartan antes, no después.
    """
    neto = 1 - RESERVA_PRUEBAS_DOCS - MARGEN_IMPRESOS
    return round(horas_disponibles * neto, 2)


def recortar(funcionalidades, horas_disponibles=HORAS_DISPONIBLES):
    """Separa lo que entra en el MVP de lo que queda fuera, y dice por qué.

    El orden de intento sigue las reglas: primero los imprescindibles, y entre
    ellos el más barato, para que lo caro no se coma el presupuesto del resto.
    """
    limite = presupuesto(horas_disponibles)
    usado = 0.0
    dentro, fuera = [], []

    orden = sorted(
        funcionalidades,
        key=lambda f: (f["tipo"] != "imprescindible", horas_reales(f)),
    )
    for funcionalidad in orden:
        costo = horas_reales(funcionalidad)
        if funcionalidad["sistema_real"]:
            fuera.append((funcionalidad, "requiere datos o sistemas reales"))
        elif usado + costo <= limite:
            dentro.append(funcionalidad)
            usado += costo
        else:
            fuera.append((funcionalidad, "no cabe en el presupuesto"))
    return dentro, fuera, usado


def capas_faltantes(dentro):
    """Capas obligatorias que ninguna funcionalidad del MVP cubre."""
    return CAPAS_OBLIGATORIAS - {f["capa"] for f in dentro}


def informe(funcionalidades=FUNCIONALIDADES, horas_disponibles=HORAS_DISPONIBLES):
    """Imprime el reparto y devuelve las horas de construcción comprometidas."""
    pedido = sum(horas_reales(f) for f in funcionalidades)
    dentro, fuera, usado = recortar(funcionalidades, horas_disponibles)

    print(
        f"Pedido: {pedido:.1f} h | Presupuesto: {presupuesto(horas_disponibles):.1f} h"
        f" ({pedido / presupuesto(horas_disponibles):.1f} veces lo disponible)"
    )
    print(f"\nDENTRO DEL MVP ({usado:.1f} h):")
    for funcionalidad in dentro:
        print(
            f"  {funcionalidad['id']} {funcionalidad['nombre']}"
            f" [{funcionalidad['capa']}, {horas_reales(funcionalidad):.1f} h]"
        )
    print("\nFUERA DE ALCANCE:")
    for funcionalidad, motivo in fuera:
        print(f"  {funcionalidad['id']} {funcionalidad['nombre']} -> {motivo}")

    faltantes = capas_faltantes(dentro)
    if faltantes:
        print("\nATENCION: capas obligatorias sin cubrir:", ", ".join(sorted(faltantes)))
    else:
        print("\nLas tres capas obligatorias estan cubiertas.")
    return usado


def main():
    """Lee las horas del mando y muestra el informe del presupuesto."""
    analizador = argparse.ArgumentParser(
        description="Calcula que funcionalidades del Hotel Amaru caben en las horas."
    )
    analizador.add_argument(
        "--horas",
        type=float,
        default=HORAS_DISPONIBLES,
        help=f"horas disponibles en total (por defecto {HORAS_DISPONIBLES})",
    )
    argumentos = analizador.parse_args()
    informe(horas_disponibles=argumentos.horas)


if __name__ == "__main__":
    main()
