"""Busca secretos en el repositorio y en la imagen (CMID 23491).

Cinco comprobaciones, las de la actividad:

- SEC-1 los archivos del repositorio no tienen valores con forma de secreto;
- SEC-2 ninguna variable con nombre de secreto tiene valor en el .env.example;
- SEC-3 el .env no está versionado;
- SEC-4 la imagen no añade valores con forma de secreto respecto de su base;
- SEC-5 el repositorio tampoco tiene una clave de Google escrita.

Los valores nunca se imprimen: se muestran ocultos con ``ocultar()``, porque un
buscador de secretos que los imprime en la terminal los deja en el historial.

Qué se revisa y qué no: se revisan los archivos de texto del proyecto (código,
documentación y configuración) y de la imagen solo su configuración
(``docker inspect``), nunca un contenedor en ejecución. El ``.env`` y
``credenciales.json`` quedan fuera porque **son** el lugar legítimo de los
secretos: si el .env se editara con una llave real, tenerlo dentro del
repositorio sería el problema, y eso es justo lo que comprueba SEC-3.

Uso:
    python buscar_secretos.py
    python buscar_secretos.py hotel-amaru/api:0.1
"""

import re
import subprocess
import sys
from pathlib import Path

IMAGEN = sys.argv[1] if len(sys.argv) > 1 else "hotel-amaru/api:0.1"

# Una clave de Gemini tiene una forma inconfundible: AIza y 35 caracteres más.
CLAVE_GOOGLE = re.compile(r"AIza[0-9A-Za-z_\-]{35}")

NOMBRE_SECRETO = re.compile(r"KEY|TOKEN|SECRET|PASSWORD", re.IGNORECASE)

# Nombre con pinta de secreto, igual y un valor que parece un secreto. El valor
# se valida luego con ``parece_secreto``: sin eso, `max_tokens=0.0` en una
# ficha entraría como hallazgo y el verificador perdería credibilidad.
ASIGNACION = re.compile(
    r"(?i)\b([A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*)\s*=\s*([^\s#\"']{4,})"
)

# La misma idea dentro de un .py, donde el valor suele ir entre comillas.
ASIGNACION_PY = re.compile(
    r"(?i)\b([A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*)\s*=\s*[\"']([^\"']{4,})[\"']"
)

# El mismo nombre con su valor literal, separados en dos grupos: SEC-4 necesita
# el nombre para saber si ese par ya venia en la imagen base.
PATRON_VALOR = re.compile(
    r"([A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*)=([^\s\"]{6,})"
)

# Forma de un valor literal: letras, dígitos, guiones y puntos. Un secreto real
# lo cumple; una expresión (`os.environ[...]`), una llamada o un número suelto
# no, y son los que producen falsos positivos.
LITERAL = re.compile(r"^[A-Za-z0-9_.\-]+$")


SUFIJOS = (".py", ".md", ".yaml", ".yml", ".txt", ".json", ".sh", ".ini", ".toml", ".example")

# El .env es el lugar legítimo; el resto son carpetas generadas o binarias.
IGNORAR = {
    ".git",
    "venv",
    ".venv",
    "__pycache__",
    ".pytest_cache",
    "vectorstore",
    "imgs",
    "postman",
    ".postman",
    "node_modules",
}
IGNORAR_ARCHIVOS = {".env", "credenciales.json"}


def archivos():
    """Recorre los archivos de texto del repositorio, sin los ignorados."""
    for ruta in sorted(Path(".").rglob("*")):
        if not ruta.is_file():
            continue
        if any(parte in IGNORAR for parte in ruta.parts):
            continue
        if ruta.name in IGNORAR_ARCHIVOS:
            continue
        if ruta.suffix in SUFIJOS or ruta.name == "Dockerfile":
            yield ruta


def ocultar(valor):
    """Deja ver tres caracteres y oculta el resto: nunca se imprime el secreto."""
    return valor[:3] + "***"


def leer(ruta):
    """Devuelve el texto del archivo, o cadena vacía si no se puede leer."""
    try:
        return ruta.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def parece_secreto(valor):
    """True si el valor tiene forma de secreto literal y no de expresión.

    Un valor de referencia (``${VARIABLE:-x}``), una expresión de Python o un
    número de configuración no son secretos; una llave sí. El criterio es
    conservador a propósito: mejor no señalar que llenar el informe de ruido.
    """
    if valor.startswith(("${", "$", "(", "[", "{", ".")):
        return False
    if len(valor) < 8 or not LITERAL.match(valor):
        return False
    if valor.replace(".", "").isdigit():
        return False
    return any(letra.isalpha() for letra in valor)


def sospechas(texto, es_python):
    """Devuelve los valores con forma de secreto que aparecen en un texto."""
    patron = ASIGNACION_PY if es_python else ASIGNACION
    return [m.group(2) for m in patron.finditer(texto) if parece_secreto(m.group(2))]



def revisar_archivos():
    """SEC-1: ningún archivo del repositorio guarda un valor con forma de secreto."""
    hallazgos = []
    for ruta in archivos():
        for valor in sospechas(leer(ruta), ruta.suffix == ".py"):
            hallazgos.append(f"{ruta}: {ocultar(valor)}")
    if hallazgos:
        return False, "valores sospechosos en: " + "; ".join(hallazgos[:5])
    return True, "ningun archivo guarda valores con forma de secreto"


def ejemplo_sin_valores():
    """SEC-2: el .env.example declara los nombres y deja los secretos vacíos."""
    ruta = Path(".env.example")
    texto = leer(ruta)
    if not texto:
        return False, "no existe .env.example"
    con_valor = []
    for linea in texto.splitlines():
        if linea.strip().startswith("#") or "=" not in linea:
            continue
        nombre, _, valor = linea.partition("=")
        if NOMBRE_SECRETO.search(nombre) and valor.strip():
            con_valor.append(nombre.strip())
    if con_valor:
        return False, f"secretos con valor en .env.example: {con_valor}"
    return True, "el .env.example no trae valores secretos"


def env_ignorado():
    """SEC-3: git no sigue el .env (el archivo puede existir, pero no se sube)."""
    r = subprocess.run(
        ["git", "check-ignore", "-q", ".env"],
        capture_output=True,
        text=True,
    )
    if r.returncode != 0:
        return False, "el .env no esta excluido en .gitignore"
    return True, "el .env esta excluido por git"


def inspeccion(imagen):
    """Devuelve el JSON de ``docker image inspect``, o vacío si la imagen no está."""
    r = subprocess.run(
        ["docker", "image", "inspect", imagen],
        capture_output=True,
        text=True,
    )
    return r.stdout if r.returncode == 0 else ""


def imagen_base(ruta=Path("Dockerfile")):
    """Imagen del primer ``FROM``, que es la que aporta los valores heredados."""
    for linea in leer(Path(ruta)).splitlines():
        partes = linea.split()
        if len(partes) > 1 and partes[0].upper() == "FROM":
            return partes[1]
    return ""


def configuracion_imagen():
    """SEC-4: la imagen no *añade* valores con forma de secreto a su configuración.

    Se descuenta lo que ya trae la imagen base del ``FROM``: ese ``ENV`` no lo
    puso el proyecto. Sin la resta, el ``GPG_KEY`` —la clave pública con la que
    las imágenes oficiales de Python verifican sus firmas— haría fallar cualquier
    imagen derivada. Lo que esta imagen añade, en cambio, sí se informa como fallo.
    """
    texto = inspeccion(IMAGEN)
    if not texto:
        return False, f"no existe la imagen {IMAGEN}"
    base = imagen_base()
    heredado = inspeccion(base) if base else ""
    valores = []
    for encontrado in PATRON_VALOR.finditer(texto):
        nombre, valor = encontrado.group(1), encontrado.group(2)
        if valor.startswith("$") or f"{nombre}={valor}" in heredado:
            continue
        valores.append(valor)
    if valores:
        return False, f"la imagen guarda: {[ocultar(v) for v in valores]}"
    origen = base or "su base"
    return True, f"{IMAGEN} no añade valores con forma de secreto respecto de {origen}"


def clave_google():
    """SEC-5: ninguna clave de Google (AIza...) aparece en el repositorio."""
    for ruta in archivos():
        if CLAVE_GOOGLE.search(leer(ruta)):
            return False, f"clave de Google escrita en {ruta}"
    return True, "ninguna clave de Google en el repositorio"


COMPROBACIONES = [
    ("SEC-1", "archivos sin valores sospechosos", revisar_archivos),
    ("SEC-2", ".env.example sin valores", ejemplo_sin_valores),
    ("SEC-3", ".env fuera de git", env_ignorado),
    ("SEC-4", "imagen sin valores secretos", configuracion_imagen),
    ("SEC-5", "sin claves de Google escritas", clave_google),
]


def ejecutar():
    """Imprime una línea por comprobación y devuelve True si se cumplen todas."""
    cumplidas = 0
    for id_, descripcion, prueba in COMPROBACIONES:
        try:
            ok, evidencia = prueba()
        except Exception as error:  # noqa: BLE001 - se informa, no se propaga
            ok, evidencia = False, f"error: {error!r}"
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    total = len(COMPROBACIONES)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return cumplidas == total


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)

