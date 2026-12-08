"""Comprueba que el plan, las pruebas y su aislamiento cumplen la actividad.

Lee ``docs/pruebas_parciales.md`` y revisa cinco reglas sobre los archivos que el
plan declara:

- PAR-1: el plan existe, tiene al menos cuatro componentes con sus columnas
  llenas y cada archivo declarado existe;
- PAR-2: cada archivo tiene al menos tres pruebas y una cuyo nombre empieza por
  ``test_contrato``;
- PAR-3: ninguna prueba usa red, procesos, Docker, el cliente HTTP de la
  aplicación ni el entorno real;
- PAR-4: las pruebas de cada archivo pasan;
- PAR-5: cada defecto anotado en el plan fue detectado.

Uso, desde la raíz del repositorio:
    python verificar_parciales.py
"""

import re
import subprocess
import sys
from pathlib import Path

PLAN = Path("docs/pruebas_parciales.md")

COLUMNAS = [
    "Componente",
    "Entrada",
    "Salida",
    "Doble",
    "Archivo",
    "Defecto introducido",
    "Detectado",
]

MINIMO_COMPONENTES = 4
MINIMO_PRUEBAS = 3

# Patrones que una prueba parcial no puede contener, con la razón de cada uno.
PROHIBIDO = {
    r"^\s*(?:import|from)\s+(?:httpx|requests|socket|urllib|subprocess)": "usa red o procesos",
    r"^\s*(?:import|from)\s+docker\b": "usa Docker",
    r"\bTestClient\b": "usa el cliente HTTP de FastAPI",
    r"\bservicio\.main\b|from servicio import .*\bmain\b": "importa la aplicacion",
    r"\bos\.environ\b|\bos\.getenv\b|dotenv": "lee el entorno real (usa monkeypatch)",
}


def filas_del_plan():
    """Convierte las filas de la tabla del plan en diccionarios."""
    if not PLAN.exists():
        return None

    filas = []
    for linea in PLAN.read_text(encoding="utf-8").splitlines():
        if not linea.startswith("|"):
            continue
        celdas = [celda.strip() for celda in linea.strip().strip("|").split("|")]
        if celdas[0] == "Componente" or set(celdas[0]) <= set("-: "):
            continue
        if len(celdas) == len(COLUMNAS):
            filas.append(dict(zip(COLUMNAS, celdas)))
    return filas


def plan_completo():
    """PAR-1: el plan tiene componentes, columnas llenas y archivos reales."""
    filas = filas_del_plan()
    if filas is None:
        return False, f"no existe {PLAN}"
    if len(filas) < MINIMO_COMPONENTES:
        return False, f"hay {len(filas)} componente(s) y se piden {MINIMO_COMPONENTES}"

    problemas = []
    for fila in filas:
        vacias = [columna for columna in COLUMNAS[:5] if not fila[columna]]
        if vacias:
            problemas.append(f"{fila['Componente']}: vacio {vacias}")
        elif not Path(fila["Archivo"]).exists():
            problemas.append(f"{fila['Componente']}: no existe {fila['Archivo']}")

    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(filas)} componentes con sus archivos"


def archivos_del_plan():
    """Devuelve las rutas de los archivos de pruebas que declara el plan."""
    return [Path(fila["Archivo"]) for fila in (filas_del_plan() or [])]


def pruebas_suficientes():
    """PAR-2: cada archivo tiene 3+ pruebas y una de contrato."""
    archivos = archivos_del_plan()
    if not archivos:
        return False, "el plan no tiene archivos"

    problemas = []
    for archivo in archivos:
        if not archivo.exists():
            continue
        texto = archivo.read_text(encoding="utf-8")
        pruebas = re.findall(r"^def (test_\w+)", texto, re.MULTILINE)
        if len(pruebas) < MINIMO_PRUEBAS:
            problemas.append(f"{archivo.name}: {len(pruebas)} prueba(s)")
        elif not any(nombre.startswith("test_contrato") for nombre in pruebas):
            problemas.append(f"{archivo.name}: sin test_contrato")

    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(archivos)} archivos con 3+ pruebas y contrato"


def pruebas_aisladas():
    """PAR-3: ninguna prueba toca red, procesos, Docker ni el entorno real."""
    archivos = archivos_del_plan()
    if not archivos:
        return False, "el plan no tiene archivos"

    problemas = []
    for archivo in archivos:
        if not archivo.exists():
            continue
        for numero, linea in enumerate(
            archivo.read_text(encoding="utf-8").splitlines(), 1
        ):
            for patron, motivo in PROHIBIDO.items():
                if re.search(patron, linea):
                    problemas.append(f"{archivo.name}:{numero} {motivo}")

    if problemas:
        return False, "; ".join(problemas)
    return True, "sin red, sin Docker, sin entorno real"


def pruebas_pasan():
    """PAR-4: las pruebas de cada archivo del plan pasan."""
    archivos = archivos_del_plan()
    if not archivos:
        return False, "el plan no tiene archivos"

    problemas, total = [], 0
    for archivo in archivos:
        if not archivo.exists():
            continue
        resultado = subprocess.run(
            [sys.executable, "-m", "pytest", str(archivo), "-q", "--tb=no"],
            capture_output=True,
            text=True,
        )
        resumen = (resultado.stdout.strip().splitlines() or [""])[-1]
        pasan = re.search(r"(\d+) passed", resumen)
        total += int(pasan.group(1)) if pasan else 0
        if resultado.returncode != 0:
            problemas.append(f"{archivo.name}: {resumen}")

    if problemas:
        return False, "; ".join(problemas)
    return True, f"pasan {total} pruebas"


def defectos_detectados():
    """PAR-5: cada defecto anotado en el plan fue detectado."""
    filas = filas_del_plan() or []
    problemas = []
    for fila in filas:
        if not fila["Defecto introducido"]:
            problemas.append(f"{fila['Componente']}: sin defecto anotado")
        elif fila["Detectado"].lower() not in ("si", "sí"):
            problemas.append(
                f"{fila['Componente']}: Detectado = {fila['Detectado']!r}"
            )

    if not filas:
        return False, "el plan no tiene filas"
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(filas)} defectos detectados"


COMPROBACIONES = [
    ("PAR-1", "plan con sus componentes y archivos", plan_completo),
    ("PAR-2", "3+ pruebas y una de contrato", pruebas_suficientes),
    ("PAR-3", "pruebas aisladas", pruebas_aisladas),
    ("PAR-4", "las pruebas pasan", pruebas_pasan),
    ("PAR-5", "cada defecto fue detectado", defectos_detectados),
]


def ejecutar():
    """Imprime una línea por regla y devuelve True si se cumplen todas."""
    cumplidas = 0
    for identificador, descripcion, prueba in COMPROBACIONES:
        try:
            ok, evidencia = prueba()
        except Exception as error:
            ok, evidencia = False, f"error: {error!r}"
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {identificador} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0

    total = len(COMPROBACIONES)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return cumplidas == total


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)

