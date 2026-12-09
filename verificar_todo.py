"""Ejecuta los verificadores del repositorio y resume el resultado en una tabla.

Uso, desde la raíz del repositorio:

    python verificar_todo.py
    python verificar_todo.py --solo readme
    python verificar_todo.py --seguir
    python verificar_todo.py --completo
    python verificar_todo.py --lista

Cada verificador del proyecto se escribe para poder correrse solo: imprime una
línea por regla, un recuento ``n de m`` y sale con código 0 únicamente si las
cumple todas. Ese contrato es el que hace posible esta puerta: aquí no se
reimplementa ninguna comprobación, se ejecutan las que ya existen y se lee su
recuento. Si una regla cambia, cambia en su verificador y esta tabla la recoge
sin tocar una línea.

Por defecto corre los que no necesitan nada externo. Quedan fuera los que
construyen o levantan la imagen (``verificar_entrega.py``, ``buscar_secretos.py``,
``verificar_imagen.py``, ``verificar_stack.py``, ``probar_en_frio.py``) y los que
gastan cuota de embeddings (``verificar_mitigaciones.py``), porque una puerta que
tarda minutos o cuesta dinero deja de usarse. ``--completo`` los incluye y avisa
de lo que va a gastar. ``--solo`` busca por nombre y ejecuta lo pedido aunque sea
de la familia cara: si alguien nombra un verificador, sabe lo que pide.

Sin ``--seguir`` se detiene en el primer fallo, como ``verificar_ficha_completa``:
un fallo temprano suele explicar los siguientes y una lista de catorce fallos
encadenados no se lee.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
TIEMPO_MAXIMO = 900

# (nombre, familia, qué comprueba) — en el orden en que se ejecutan: primero los
# que solo leen el repositorio, después los que corren la suite, al final los
# caros. La familia "rapido" es la que se ejecuta por defecto.
VERIFICADORES = [
    ("verificar_decisiones.py", "rapido", "decisiones, limitaciones y su cruce"),
    ("verificar_dockerfile.py", "rapido", "las siete reglas del Dockerfile"),
    ("verificar_ficha.py", "rapido", "la forma de la ficha de diseño"),
    ("verificar_ficha_completa.py", "rapido", "las cinco secciones de la ficha"),
    ("verificar_matriz.py", "rapido", "la Matriz de Pruebas y su registro"),
    ("verificar_registro.py", "rapido", "el registro de la ejecución completa"),
    ("verificar_transferencia.py", "rapido", "la prueba de transferencia"),
    ("verificar_servicio.py", "rapido", "los criterios CA-01 a CA-04"),
    ("verificar_riesgos.py", "rapido", "la matriz y la evidencia de cada riesgo"),
    ("verificar_parciales.py", "rapido", "plan de pruebas y aislamiento"),
    ("verificar_readme.py", "rapido", "las ocho reglas del README y la suite"),
    ("generar_api_md.py", "rapido", "la referencia de la API al día", ["--comprobar"]),
    ("medir_guion.py", "rapido", "el ritmo del guion de la defensa"),
    ("verificar_ejecucion.py", "docker", "escenarios, bitácora y la solución arriba"),
    ("verificar_entrega.py", "docker", "la entrega completa y la composición"),
    ("buscar_secretos.py", "docker", "los secretos del repositorio y de la imagen"),
    ("ensayo_demo.py", "docker", "los siete pasos de la demo, con el servicio arriba"),
    ("verificar_imagen.py", "docker", "la imagen en ejecución, seis comprobaciones"),
    ("verificar_stack.py", "docker", "la composición levantada y apagada"),
    ("probar_en_frio.py", "docker", "el README sobre un clon limpio"),
    ("verificar_mitigaciones.py", "cuota", "ataques, índice doble y fugas"),
]

FAMILIAS = {
    "rapido": "solo lee el repositorio (por defecto)",
    "docker": "necesita la imagen o la composición",
    "cuota": "gasta cuota de embeddings",
}

RECUENTO = re.compile(r"(\d+)\s+de\s+(\d+)\b")



def _partes(entrada) -> tuple[str, str, str, list[str]]:
    """Normaliza una entrada de VERIFICADORES a (nombre, familia, qué, args)."""
    nombre, familia, que = entrada[:3]
    argumentos = list(entrada[3]) if len(entrada) > 3 else []
    return nombre, familia, que, argumentos


def ejecutar(nombre: str, argumentos: list[str] | None = None) -> tuple[int, str, float]:
    """Corre un verificador y devuelve su código, su salida y lo que tardó."""
    inicio = time.perf_counter()
    proceso = subprocess.run(
        [sys.executable, nombre, *(argumentos or [])],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        timeout=TIEMPO_MAXIMO,
    )
    segundos = time.perf_counter() - inicio
    salida = (proceso.stdout or "") + (proceso.stderr or "")
    return proceso.returncode, salida, segundos


def leer_recuento(salida: str) -> tuple[int, int] | None:
    """Devuelve el último ``n de m`` de la salida, o None si no lo imprime."""
    encontrados = RECUENTO.findall(salida)
    if not encontrados:
        return None
    cumplidas, total = encontrados[-1]
    return int(cumplidas), int(total)


def leer_fallos(salida: str) -> list[str]:
    """Devuelve las líneas que empiezan por FALLA, que son las que se leen."""
    return [linea.strip() for linea in salida.splitlines() if linea.startswith("FALLA")]


def segundos(valor: float) -> str:
    """Formatea el tiempo con coma decimal, como el resto de la documentación."""
    return f"{valor:.1f} s".replace(".", ",")


def seleccionar(solo: list[str] | None, completo: bool) -> list[tuple[str, str, str]]:
    """Filtra por nombre si se pidió, y por familia si no."""
    if solo:
        pedidos = [texto.removesuffix(".py") for texto in solo]
        elegidos = [v for v in VERIFICADORES if any(p in _partes(v)[0] for p in pedidos)]
        faltan = [p for p in pedidos if not any(p in _partes(v)[0] for v in elegidos)]
        if faltan:
            nombres = ", ".join(faltan)
            raise SystemExit(f"No hay verificador que coincida con: {nombres}")
        return elegidos
    familias = {"rapido", "docker", "cuota"} if completo else {"rapido"}
    return [v for v in VERIFICADORES if _partes(v)[1] in familias]


def tabla() -> None:
    """Imprime la lista de verificadores sin ejecutar ninguno."""
    print(f"{'verificador':28} {'familia':7} qué comprueba")
    for entrada in VERIFICADORES:
        nombre, familia, que, _args = _partes(entrada)
        print(f"{nombre:28} {familia:7} {que}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Ejecuta los verificadores del repositorio y resume el resultado."
    )
    parser.add_argument(
        "--solo",
        nargs="+",
        metavar="NOMBRE",
        help="ejecuta solo los que coincidan con el nombre (admite varios)",
    )
    parser.add_argument(
        "--seguir",
        action="store_true",
        help="no se detiene en el primer fallo",
    )
    parser.add_argument(
        "--completo",
        action="store_true",
        help="incluye los que necesitan Docker o gastan cuota",
    )
    parser.add_argument(
        "--lista",
        action="store_true",
        help="muestra los verificadores y su familia sin ejecutar",
    )
    opciones = parser.parse_args(argv)

    if opciones.lista:
        tabla()
        return 0

    elegidos = seleccionar(opciones.solo, opciones.completo)
    fuera = len(VERIFICADORES) - len(elegidos)
    familias = sorted({_partes(v)[1] for v in elegidos} - {"rapido"})
    aviso = f" — incluye {', '.join(familias)}" if familias else ""
    print(f"Ejecutando {len(elegidos)} verificadores{aviso}")
    if fuera and not opciones.solo:
        print(f"Quedan {fuera} fuera: --completo los incluye")
    print()

    verdes = 0
    fallidos: list[str] = []
    for entrada in elegidos:
        nombre, _familia, _que, argumentos = _partes(entrada)
        codigo, salida, tardados = ejecutar(nombre, argumentos)
        recuento = leer_recuento(salida)
        cifra = f"{recuento[0]} de {recuento[1]}" if recuento else "sin recuento"
        estado = "PASA " if codigo == 0 else "FALLA"
        print(f"{estado} {cifra:12} {nombre:28} {segundos(tardados)}")
        if codigo == 0:
            verdes += 1
            continue
        fallidos.append(nombre)
        for linea in leer_fallos(salida)[:4]:
            print(f"       {linea}")
        if not opciones.seguir:
            print("\nSe detiene en el primer fallo: --seguir continúa.")
            break

    ejecutados = verdes + len(fallidos)
    print()
    print(f"{verdes} de {ejecutados} verificadores en verde")
    if fallidos:
        for nombre in fallidos:
            print(f"  revisa {nombre}")
        return 1
    if ejecutados < len(elegidos):
        print(f"  {len(elegidos) - ejecutados} sin ejecutar")
    if fuera and not opciones.solo and not opciones.completo:
        print(f"  {fuera} fuera de la puerta rápida: --completo los incluye")
    return 0


if __name__ == "__main__":
    sys.exit(main())
