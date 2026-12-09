"""Cuenta las fricciones del diario por sección del README.

Uso, desde la raíz del repositorio:

    python contar_friccion.py
    python contar_friccion.py --readme README.md

Sin argumentos cuenta las filas numeradas de ``docs/diario_de_friccion.md`` y
agrupa la última columna, que es la sección del README donde habría estado la
respuesta. Con ``--readme`` comprueba además que ese README tenga cada sección
que el diario pide, y termina con código 1 si falta alguna: es la otra cara de
la actividad, la que convierte cada fricción en una tarea del README.

Una fila cuenta solo si tiene exactamente cuatro celdas y la primera es un
número. Si en «qué pasó» se cuela una tubería, la fila queda con cinco celdas y
el script la ignora en silencio, así que la suma de las cuentas debe coincidir
con las filas escritas.

Desviaciones conscientes respecto de la lección 25339, todas por este proyecto:

- ``normal`` y ``secciones`` no se copian: se importan de ``verificar_readme``,
  que las escribió en la actividad anterior y documentó que este script llegaría
  a usarlas. Aquel ``secciones`` se queda con los títulos de nivel dos, que es
  el nivel con el que este README separa sus secciones.
- El diario nombra «Qué hace» y «El servicio HTTP», que son los títulos reales
  de este README, en lugar de «Descripción». El caso especial de la lección para
  «descripcion» se conserva, porque un diario ajeno puede seguir usándolo.
- ``--readme`` sin ruta termina con código 2 y un mensaje; la lección habría
  lanzado ``IndexError``.
"""

import sys
from collections import Counter
from pathlib import Path

from verificar_readme import normal, secciones

DIARIO = Path("docs/diario_de_friccion.md")
CELDAS = 4


def leer_diario(ruta=DIARIO):
    """Sección de cada fila numerada de la tabla, que es su última celda."""
    filas = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
        if len(celdas) == CELDAS and celdas[0].isdigit():
            filas.append(celdas[3])
    return filas


def falta_en(readme, seccion):
    """¿Le falta al README esa sección del diario?

    «Descripción» no lleva encabezado propio en el caso modelo, así que se pide
    que lo que hay bajo el título principal tenga al menos tres líneas. El
    resto se busca por nombre dentro de los títulos de nivel dos.
    """
    partes = secciones(readme.read_text(encoding="utf-8"))
    if normal(seccion) == "descripcion":
        primero = next(iter(partes.values()), "")
        return len([linea for linea in primero.splitlines() if linea.strip()]) < 3
    return not any(normal(seccion) in titulo for titulo in partes)


def main(argumentos):
    try:
        filas = leer_diario()
    except FileNotFoundError:
        print(f"no encuentro {DIARIO}: ejecútame en la raíz del repositorio")
        return 2
    cuentas = Counter(filas)
    for seccion, cuantas in sorted(cuentas.items(), key=lambda par: (-par[1], par[0])):
        print(f"{seccion:<22}{cuantas}")
    print(f"\n{len(filas)} fricciones en {len(cuentas)} secciones")
    if "--readme" not in argumentos:
        return 0
    posicion = argumentos.index("--readme")
    if posicion + 1 >= len(argumentos):
        print("--readme necesita la ruta de un README")
        return 2
    readme = Path(argumentos[posicion + 1])
    faltan = [seccion for seccion in cuentas if falta_en(readme, seccion)]
    for seccion in faltan:
        print(f"FALTA la seccion {seccion}")
    if faltan:
        return 1
    print(f"{readme} tiene las {len(cuentas)} secciones del diario")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
