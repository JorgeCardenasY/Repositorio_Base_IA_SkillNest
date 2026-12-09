"""Verifica el registro de la ejecución completa (U3.4-09).

Comprueba seis cosas sobre ``docs/registro_ejecucion.md``, no sobre la
composición: no necesita que la solución esté levantada.

- REG-1: existen las marcas de la zona automática y las tres secciones manuales;
- REG-2: las tres secciones están escritas, sin ``[COMPLETAR]`` y con texto
  suficiente;
- REG-3: el commit anotado existe, la ejecución se hizo sin cambios sin confirmar
  y el código no cambió después (solo se acepta que cambie ``docs/``, porque
  confirmar el registro es un cambio legítimo);
- REG-4: las cifras son coherentes entre sí y con ``escenarios.py``, y ninguna
  prueba falla;
- REG-5: si un componente corrió con respaldo, la sección "Qué no se probó" lo
  nombra;
- REG-6: el registro no tiene forma de secreto y ``.env`` no está versionado.

Uso, desde la raíz del repositorio:
    python verificar_registro.py
"""

import re
import subprocess
import sys
from pathlib import Path

from buscar_secretos import ASIGNACION, CLAVE_GOOGLE
from escenarios import ESCENARIOS

REGISTRO = Path("docs/registro_ejecucion.md")
INICIO, FIN = "<!-- AUTO:INICIO -->", "<!-- AUTO:FIN -->"
SECCIONES = ["Qué se observó", "Qué no se probó", "Siguiente paso"]
MINIMO_CARACTERES = 40

COMMIT = re.compile(r"\| Commit del código \| ([0-9a-f]{7,40}) \(([^)]*)\) \|")
CIFRA = re.compile(r"Escenarios: (\d+) de (\d+) cumplidos")
FILA = re.compile(r"^\| (E-\d+) \| [^|]+ \| ([^|]+) \|$", re.MULTILINE)
PRUEBAS = re.compile(r"Pruebas automáticas: (\d+) pasan, (\d+) fallan")


def leer():
    """Devuelve el registro o ``None`` si no existe."""
    if not REGISTRO.exists():
        return None
    return REGISTRO.read_text(encoding="utf-8")


def seccion(texto, titulo):
    """Cuerpo de una sección ``## título`` hasta la siguiente."""
    patron = rf"^## {re.escape(titulo)}\n(.*?)(?=^## |\Z)"
    encontrado = re.search(patron, texto, re.MULTILINE | re.DOTALL)
    return encontrado.group(1).strip() if encontrado else None


def git(*args):
    """Ejecuta git y devuelve el código de salida y la salida estándar."""
    resultado = subprocess.run(["git", *args], capture_output=True, text=True)
    return resultado.returncode, resultado.stdout.strip()


def estructura(texto):
    """REG-1: marcas de la zona automática y las tres secciones manuales."""
    if INICIO not in texto or FIN not in texto:
        return False, "faltan las marcas AUTO:INICIO / AUTO:FIN"

    faltan = [titulo for titulo in SECCIONES if seccion(texto, titulo) is None]
    if faltan:
        return False, f"faltan las secciones {faltan}"
    return True, "zona automática y tres secciones manuales"


def manual_completo(texto):
    """REG-2: las secciones están escritas y no queda la marca [COMPLETAR]."""
    problemas = []
    for titulo in SECCIONES:
        cuerpo = seccion(texto, titulo) or ""
        if "[COMPLETAR]" in cuerpo:
            problemas.append(f"'{titulo}' sigue sin completar")
        elif len(cuerpo) < MINIMO_CARACTERES:
            problemas.append(f"'{titulo}' es demasiado breve")

    if problemas:
        return False, "; ".join(problemas)
    return True, "las tres secciones están escritas"


def commit_vigente(texto):
    """REG-3: el registro identifica el código y ese código no cambió después."""
    encontrado = COMMIT.search(texto)
    if not encontrado:
        return False, "el registro no trae un commit del código"

    hash_corto, estado = encontrado.groups()
    if estado != "sin cambios":
        return False, f"se ejecutó {estado}"

    codigo, _ = git("cat-file", "-e", f"{hash_corto}^{{commit}}")
    if codigo != 0:
        return False, f"el commit {hash_corto} no existe en este repositorio"

    _, cambios = git("diff", "--name-only", hash_corto, "HEAD")
    de_codigo = [
        archivo
        for archivo in cambios.splitlines()
        if not archivo.startswith("docs/")
    ]
    if de_codigo:
        return False, f"el código cambió después de {hash_corto}: {de_codigo[:3]}"
    return True, f"{hash_corto} sigue siendo el código actual"



def cifras_coherentes(texto):
    """REG-4: las cifras coinciden con la tabla y con ``escenarios.py``."""
    cifra, pruebas_ = CIFRA.search(texto), PRUEBAS.search(texto)
    if not (cifra and pruebas_):
        return False, "faltan las cifras de escenarios o de pruebas"

    cumplidos, total = int(cifra.group(1)), int(cifra.group(2))
    filas = FILA.findall(texto)
    pasan = sum(1 for _, resultado in filas if resultado.strip() == "pasa")

    problemas = []
    if total != len(ESCENARIOS):
        problemas.append(
            f"dice {total} escenarios y escenarios.py tiene {len(ESCENARIOS)}"
        )
    if (len(filas), pasan) != (total, cumplidos):
        problemas.append(
            f"la tabla suma {pasan} de {len(filas)}, la cifra dice "
            f"{cumplidos} de {total}"
        )
    if int(pruebas_.group(2)) != 0:
        problemas.append(f"hay {pruebas_.group(2)} pruebas que fallan")

    if problemas:
        return False, "; ".join(problemas)
    return True, f"{cumplidos} de {total}; {pruebas_.group(1)} pruebas pasan"


def respaldos_declarados(texto):
    """REG-5: un componente con respaldo se nombra en "Qué no se probó"."""
    encontrado = re.search(r"\| ([^|]+) \| respaldo \|", texto)
    if not encontrado:
        return True, "no se usó ningún respaldo"

    componente = encontrado.group(1).strip()
    limites = seccion(texto, "Qué no se probó") or ""
    falta = [
        palabra
        for palabra in (componente.lower(), "respaldo")
        if palabra not in limites.lower()
    ]
    if falta:
        return False, (
            f"'{componente}' corrió con respaldo y 'Qué no se probó' no nombra "
            f"{falta}"
        )
    return True, f"'{componente}' con respaldo, declarado en el registro"


def sin_secretos(texto):
    """REG-6: sin valores con forma de secreto y con ``.env`` fuera de git."""
    if CLAVE_GOOGLE.search(texto) or ASIGNACION.search(texto):
        return False, "el registro tiene forma de secreto"

    _, versionados = git("ls-files", ".env")
    if versionados:
        return False, ".env está en el repositorio"
    return True, "ningún valor con forma de secreto"


COMPROBACIONES = [
    ("REG-1", "estructura del registro", estructura),
    ("REG-2", "secciones manuales escritas", manual_completo),
    ("REG-3", "commit vigente", commit_vigente),
    ("REG-4", "cifras coherentes con la tabla", cifras_coherentes),
    ("REG-5", "respaldos declarados", respaldos_declarados),
    ("REG-6", "sin secretos", sin_secretos),
]


def ejecutar():
    """Imprime una línea por regla y devuelve True si se cumplen todas."""
    texto = leer()
    if texto is None:
        print(f"FALLA REG-1 no existe {REGISTRO}")
        return False

    cumplidas = 0
    for identificador, descripcion, prueba in COMPROBACIONES:
        try:
            ok, evidencia = prueba(texto)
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

