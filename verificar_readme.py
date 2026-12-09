"""Verifica que el README sea completo y que no mienta.

Uso, desde la raíz del repositorio:

    python verificar_readme.py

Ocho reglas, una línea por regla, y código 0 solo si se cumplen las ocho. No
usa Docker, no necesita clave y solo gasta tiempo en la última, que ejecuta la
suite de pruebas del proyecto.

Desviaciones conscientes respecto de la lección 25340, todas por este proyecto:

- ``normal`` y ``secciones`` viven aquí porque ``contar_friccion.py`` (U3.6-02)
  todavía no existe; cuando llegue, lo importará de este módulo y no al revés.
- README-2 recorre ``servicio/``, ``interfaz/`` y ``src/``: la tabla de
  configuración documenta las variables de los tres, y ``API_URL``, la de la
  interfaz, no se habría visto mirando solo el servicio.
- README-2 acepta la etiqueta ``(secreto)``/``(configuración)`` o la columna
  ``Tipo`` de la tabla del README, que es la forma que la tabla ya tenía.
- README-4 acepta un nombre de fichero suelto cuando hay uno solo en el
  proyecto (``logica.py``), falla cuando el nombre es ambiguo (``main.py`` está
  en ``servicio/`` y en ``interfaz/``) y no revisa la bitácora, que cita a
  propósito ficheros que ya se retiraron.
- README-2 no cuenta una lectura comentada: ``src/cadena.py`` conserva
  ``#api_key = os.getenv("API_KEY_AI")`` como memoria de lo que se probó.
- README-7 mira la sección de requisitos, no el texto entero: buscar «Python
  3.11» en cualquier línea daba por bueno un README que en los requisitos pedía
  3.10, que es justo el fallo que la regla debe cazar.
"""

import re
import subprocess
import sys
import textwrap
import unicodedata
from pathlib import Path

import buscar_secretos

README = Path("README.md")
SECCIONES = {
    "requisitos": "Requisitos",
    "instalacion": "Instalación",
    "configuracion": "Configuración",
    "arrancar": "Cómo arrancar",
    "comprobar": "Cómo comprobar",
    "pruebas": "Pruebas",
    "decisiones": "Decisiones",
    "limitaciones": "Limitaciones",
    "estructura": "Estructura",
    "problemas": "Problemas frecuentes",
}
MODULOS = {"pytest", "venv", "uvicorn"}
PERMITIDAS = {
    ".env",
    ".venv",
    "venv",
    "vectorstore",
    "vectorstore/",
    ".pytest_cache",
    ".pytest_cache/",
}
# Extensiones que el README usa para citar un fichero. Una lista cerrada evita
# confundir un nombre con punto (``requests.post``) con una ruta.
EXTENSIONES = (
    ".py",
    ".md",
    ".txt",
    ".yaml",
    ".yml",
    ".json",
    ".csv",
    ".ini",
    ".cfg",
    ".toml",
    ".sh",
    ".bat",
    ".ps1",
    ".png",
    ".jpg",
    ".svg",
    ".pdf",
    ".zip",
    ".dot",
)
# Donde se busca un nombre de fichero suelto como ``logica.py``. La raíz se
# consulta aparte: un verificador de la raíz se cita por su nombre y existe.
BUSQUEDA = (
    "servicio",
    "interfaz",
    "src",
    "tests",
    "tests/parciales",
    "docs",
    "docs/readmes",
    "datos",
)
VARIABLE = re.compile(r"""(?:environ\.get|getenv)\(\s*["']([A-Z][A-Z0-9_]*)""")
TIPO_PARENTESIS = re.compile(r"\((secreto|configuracion)\)")
TIPO_TABLA = re.compile(r"\|\s*(secreto|configuracion)\s*\|")
NOMBRE_ENTRE_COMILLAS = re.compile(r"`([A-Z][A-Z0-9_]{2,})`")


def normal(texto):
    """Minúsculas y sin tildes: «Cómo ARRANCAR» -> «como arrancar»."""
    plano = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in plano if not unicodedata.combining(c)).lower()


def secciones(texto):
    """Título normalizado -> cuerpo, para cada sección de nivel dos."""
    partes = re.split(r"(?m)^##\s+(.+?)\s*$", texto)
    return {normal(t): c for t, c in zip(partes[1::2], partes[2::2])}


def cuerpo_de(texto, clave):
    """Cuerpo de la primera sección cuyo título contiene ``clave``."""
    for titulo, cuerpo in secciones(texto).items():
        if clave in titulo:
            return cuerpo
    return ""


def sin_bitacora(texto):
    """El README sin su bitácora: ese registro cita lo que ya se retiró."""
    partes = re.split(r"(?m)^(##\s+.+)$", texto)
    salida = [partes[0]]
    for titulo, cuerpo in zip(partes[1::2], partes[2::2]):
        if "bitacora" not in normal(titulo):
            salida += [titulo, cuerpo]
    return "".join(salida)


def candidatos(texto):
    """Comandos del README: líneas de bloques y código entre comillas."""
    comandos = []
    for bloque in re.findall(r"```[^\n]*\n(.*?)```", texto, re.S):
        comandos += [linea.strip() for linea in bloque.splitlines()]
    sin_bloques = re.sub(r"```.*?```", "", texto, flags=re.S)
    comandos += re.findall(r"`([^`\n]+)`", sin_bloques)
    return [c for c in comandos if c and not c.startswith("#")]


def secciones_presentes(texto):
    """README-1: están las diez secciones que pide el diario de fricción."""
    titulos = list(secciones(texto))
    faltan = [
        nombre
        for clave, nombre in SECCIONES.items()
        if not any(clave in t for t in titulos)
    ]
    if faltan:
        return False, "faltan las secciones: " + ", ".join(faltan)
    return True, f"{len(SECCIONES)} secciones presentes"


def variables(texto):
    """README-2: la configuración del código está declarada y documentada."""
    declaradas = set(
        re.findall(
            r"^([A-Z][A-Z0-9_]*)=",
            Path(".env.example").read_text(encoding="utf-8"),
            re.M,
        )
    )
    leidas = set()
    for carpeta in ("servicio", "interfaz", "src"):
        for ruta in Path(carpeta).glob("*.py"):
            for linea in ruta.read_text(encoding="utf-8").splitlines():
                if linea.lstrip().startswith("#"):
                    continue  # una lectura comentada no lee el entorno
                leidas |= set(VARIABLE.findall(linea))
    cuerpo = cuerpo_de(texto, "configuracion")
    lineas = {}
    for nombre in NOMBRE_ENTRE_COMILLAS.findall(cuerpo):
        lineas[nombre] = next(
            (l for l in cuerpo.splitlines() if f"`{nombre}`" in l), ""
        )
    problemas = []
    for nombre in sorted(leidas - declaradas):
        problemas.append(f"{nombre} se lee en el codigo y no esta en .env")
    for nombre in sorted(declaradas - set(lineas)):
        problemas.append(f"{nombre} no esta documentada en el README")
    for nombre in sorted(set(lineas) - declaradas):
        problemas.append(f"{nombre} esta en el README y no existe")
    for nombre, linea in sorted(lineas.items()):
        tipo = normal(linea)
        if not (TIPO_PARENTESIS.search(tipo) or TIPO_TABLA.search(tipo)):
            problemas.append(f"{nombre} no dice si es secreto o configuracion")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(declaradas)} variables, todas documentadas"


def comandos_validos(texto):
    """README-3: cada comando del README apunta a algo que existe."""
    problemas, vistos = [], 0
    for comando in candidatos(texto):
        m = re.match(r"python3? +(-m +(\w+)|(\S+\.py))", comando)
        if m:
            vistos += 1
            if m.group(2) and m.group(2) not in MODULOS:
                problemas.append(f"modulo desconocido: {comando}")
            if m.group(3) and not Path(m.group(3)).is_file():
                problemas.append(f"no existe {m.group(3)}")
        m = re.match(r"cp +(\S+) +\S+$", comando)
        if m:
            vistos += 1
            if not Path(m.group(1)).is_file():
                problemas.append(f"no existe {m.group(1)}")
        m = re.match(r"pip install -r +(\S+)", comando)
        if m:
            vistos += 1
            if not Path(m.group(1)).is_file():
                problemas.append(f"no existe {m.group(1)}")
    if vistos == 0:
        return False, "el README no trae ningun comando que ejecutar"
    if problemas:
        return False, "; ".join(sorted(set(problemas)))
    return True, f"{vistos} comandos apuntan a archivos que existen"


def buscar_por_nombre(nombre):
    """Rutas del proyecto cuyo último tramo es ``nombre``."""
    return [
        str(Path(carpeta) / nombre)
        for carpeta in BUSQUEDA
        if (Path(carpeta) / nombre).is_file()
    ]


def rutas_validas(texto):
    """README-4: cada ruta o fichero que el README cita existe."""
    problemas, vistas, por_nombre = [], set(), 0
    for cita in re.findall(r"`([^`\s]+)`", sin_bitacora(texto)):
        if cita.startswith(("/", "http")) or cita in PERMITIDAS:
            continue
        if re.search(r"[{}*<>=:@$\\]", cita):
            continue
        # Una extensión suelta (``.dot``) no es un fichero; una ruta de
        # Windows (``venv\\Scripts\\activate.bat``) no se puede comprobar aquí.
        if re.fullmatch(r"\.[A-Za-z0-9]{1,5}", cita):
            continue
        # Es una ruta si termina en carpeta o en extensión; si no, es prosa
        # («la proporción de exitos/intentos») y no se revisa.
        if not (cita.endswith("/") or cita.endswith(EXTENSIONES)):
            continue
        vistas.add(cita)
        if "/" in cita or cita.endswith("/"):
            if not Path(cita.rstrip("/")).exists():
                problemas.append(f"no existe {cita}")
            continue
        if Path(cita).is_file():
            continue
        hallados = buscar_por_nombre(cita)
        if len(hallados) == 1:
            por_nombre += 1
        elif not hallados:
            problemas.append(f"no existe {cita}")
        else:
            problemas.append(
                f"{cita} es ambiguo: {', '.join(sorted(hallados))}"
            )
    if not vistas:
        return False, "el README no cita ningun archivo del proyecto"
    if problemas:
        return False, "; ".join(sorted(set(problemas)))
    detalle = f", {por_nombre} por nombre unico" if por_nombre else ""
    return True, f"{len(vistas)} rutas citadas, todas existen{detalle}"


def puertos(texto):
    """README-5: los puertos del README son los que publica la composición."""
    compose = Path("compose.yaml").read_text(encoding="utf-8")
    reales = set(re.findall(r'"(\d+):\d+"', compose))
    citados = set(re.findall(r"127\.0\.0\.1:(\d+)", texto))
    problemas = [
        f"el puerto {p} de compose.yaml no esta"
        for p in sorted(reales - citados)
    ]
    problemas += [
        f"el README usa {p} y compose.yaml no"
        for p in sorted(citados - reales)
    ]
    if problemas:
        return False, "; ".join(problemas)
    return True, "puertos del README: " + ", ".join(sorted(reales))


def sin_secretos(texto):
    """README-6: el texto no trae ninguna clave ni valor de secreto."""
    hallazgos = []
    for numero, linea in enumerate(texto.splitlines(), start=1):
        if buscar_secretos.CLAVE_GOOGLE.search(linea):
            hallazgos.append(f"linea {numero}: clave")
        if buscar_secretos.ASIGNACION.search(linea):
            hallazgos.append(f"linea {numero}: valor de secreto")
    if hallazgos:
        return False, "; ".join(hallazgos)
    return True, "ninguna clave ni valor de secreto"


def version_de_python(texto):
    """README-7: la versión que piden los requisitos es la de la imagen."""
    docker = Path("Dockerfile").read_text(encoding="utf-8")
    imagen = re.search(r"FROM python:(\d+\.\d+)", docker)
    if imagen is None:
        return False, "el Dockerfile no parte de una imagen de Python"
    pedida = re.findall(
        r"Python (\d+\.\d+)",
        cuerpo_de(texto, "requisitos") + cuerpo_de(texto, "instalacion"),
    )
    sobran = sorted(set(pedida) - {imagen.group(1)})
    if sobran:
        dice = ", ".join(sobran)
        return False, (
            f"la imagen usa {imagen.group(1)}; el README pide {dice}"
        )
    if not pedida:
        return False, f"los requisitos no dicen la version {imagen.group(1)}"
    version = imagen.group(1)
    return True, f"los requisitos y la imagen coinciden: Python {version}"


def pruebas_ejecutan(texto):
    """README-8: el comando de pruebas del README termina bien de verdad."""
    if "python -m pytest" not in texto:
        return False, "el README no dice como ejecutar las pruebas"
    corrida = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-x"],
        capture_output=True,
        text=True,
    )
    salida = corrida.stdout.strip().splitlines()
    ultima = salida[-1] if salida else ""
    if corrida.returncode != 0:
        return False, f"pytest termina con {corrida.returncode}: {ultima}"
    return True, f"el comando de pruebas del README termina bien: {ultima}"


def main():
    texto = README.read_text(encoding="utf-8")
    comprobaciones = [
        ("README-1", "secciones", secciones_presentes(texto)),
        ("README-2", "variables", variables(texto)),
        ("README-3", "comandos", comandos_validos(texto)),
        ("README-4", "rutas", rutas_validas(texto)),
        ("README-5", "puertos", puertos(texto)),
        ("README-6", "secretos", sin_secretos(texto)),
        ("README-7", "version de Python", version_de_python(texto)),
        ("README-8", "pruebas", pruebas_ejecutan(texto)),
    ]
    cumplidas = 0
    for id_, nombre, (ok, evidencia) in comprobaciones:
        cumplidas += ok
        marca = "PASA " if ok else "FALLA"
        linea = f"{marca} {id_} {nombre} -> {evidencia}"
        print(textwrap.fill(linea, 70, subsequent_indent="      "))
    total = len(comprobaciones)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return 0 if cumplidas == total else 1


if __name__ == "__main__":
    sys.exit(main())
