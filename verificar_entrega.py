"""Verifica la entrega completa de la unidad (CMID 23493).

Siete comprobaciones sobre el conjunto de lo que se entrega, las que no cubren
los verificadores anteriores:

- ENT-1 la composición es válida, tiene dos o más servicios, ninguno usa
  ``latest`` y alguno declara ``depends_on``;
- ENT-2 el README tiene las seis secciones, con sus títulos exactos;
- ENT-3 cada variable de ``.env.example`` está explicada en el README;
- ENT-4 cada archivo que el README nombra existe de verdad;
- ENT-5 cada puerto publicado por la composición está documentado;
- ENT-6 ``docs/verificacion_cruzada.md`` sigue el formato acordado;
- ENT-7 ``buscar_secretos.py`` termina con todas sus comprobaciones.

El espíritu de ENT-4 y ENT-5 es el hallazgo más común de una revisión cruzada:
el README que nombra un archivo que no existe o que olvida un puerto.

Uso:
    python verificar_entrega.py
"""

import json
import re
import subprocess
import sys
from pathlib import Path

SECCIONES = (
    "Requisitos",
    "Configuración",
    "Cómo arrancar",
    "Cómo comprobar que funciona",
    "Cómo detener",
    "Problemas frecuentes",
)
CRITERIOS = [f"VC-{n}" for n in range(1, 7)]
ESTADOS = ("PASA", "FALLA")
DECISIONES = ("aceptado", "rechazado", "aplazado")
RUTA_REVISION = Path("docs/verificacion_cruzada.md")

# Archivos citados en el README entre acentos graves, con extensión conocida.
CITADOS = re.compile(r"`([\w./-]+\.(?:py|md|yaml|yml|txt|json|sh|example|ini))`")

# El .env es el único archivo citado que no debe existir en un clon limpio.
EXCEPCIONES = {".env"}

# Las entradas de la bitácora narran archivos que ya no existen (se crearon y se
# eliminaron en unidades anteriores), así que la comprobación de ENT-4 se hace
# sobre el README sin esa sección.
BITACORA = re.compile(r"^## Bitácora.*?(?=^## )", re.M | re.S)


def leer(ruta):
    """Devuelve el texto del archivo, o ``None`` si no existe."""
    ruta = Path(ruta)
    return ruta.read_text(encoding="utf-8") if ruta.exists() else None


def configuracion():
    """Devuelve la composición resuelta por Docker, o ``None`` si no se puede leer."""
    r = subprocess.run(
        ["docker", "compose", "config", "--format", "json"],
        capture_output=True,
        text=True,
    )
    return json.loads(r.stdout) if r.returncode == 0 else None


def composicion_valida():
    """ENT-1: composición legible, con dos servicios, sin latest y con depends_on."""
    datos = configuracion()
    if datos is None:
        return False, "docker compose config no pudo leer compose.yaml"
    servicios = datos["services"]
    if len(servicios) < 2:
        return False, f"hay {len(servicios)} servicio(s) y se piden 2"
    con_latest = [
        nombre
        for nombre, servicio in servicios.items()
        if servicio.get("image", "").endswith(":latest")
    ]
    if con_latest:
        return False, f"imagen con latest en: {con_latest}"
    dependencias = [nombre for nombre, servicio in servicios.items() if "depends_on" in servicio]
    if not dependencias:
        return False, "ningun servicio declara depends_on"
    return True, f"servicios {sorted(servicios)} con depends_on"


def readme_con_secciones():
    """ENT-2: el README tiene las seis secciones, con los títulos exactos."""
    texto = leer("README.md")
    if texto is None:
        return False, "no existe README.md"
    titulos = re.findall(r"^## (.+)$", texto, re.MULTILINE)
    faltan = [seccion for seccion in SECCIONES if seccion not in titulos]
    if faltan:
        return False, f"faltan secciones: {faltan}"
    return True, f"las {len(SECCIONES)} secciones estan"


def variables_documentadas():
    """ENT-3: cada nombre de variable de .env.example aparece en el README."""
    ejemplo, readme = leer(".env.example"), leer("README.md")
    if ejemplo is None or readme is None:
        return False, "falta .env.example o README.md"
    nombres = re.findall(r"^([A-Z][A-Z0-9_]*)=", ejemplo, re.MULTILINE)
    sin_doc = [nombre for nombre in nombres if nombre not in readme]
    if sin_doc:
        return False, f"variables sin explicar en el README: {sin_doc}"
    return True, f"el README explica {nombres}"


def archivos_existentes():
    """ENT-4: cada archivo que el README nombra existe en el repositorio.

    El README cita a veces la ruta completa (``servicio/main.py``) y a veces solo
    el nombre (``logica.py``, porque su ficha se llama así), así que la ruta se
    resuelve por ruta directa y, si no, por nombre en cualquier carpeta.
    """
    readme = leer("README.md")
    if readme is None:
        return False, "no existe README.md"
    nombres = {
        ruta.name
        for ruta in Path(".").rglob("*")
        if ruta.is_file() and ".git" not in ruta.parts and "venv" not in ruta.parts
    }
    citados = sorted(set(CITADOS.findall(BITACORA.sub("", readme))) - EXCEPCIONES)
    faltan = [
        ruta
        for ruta in citados
        if not Path(ruta).exists() and Path(ruta).name not in nombres
    ]
    if faltan:
        return False, f"el README cita archivos que no existen: {faltan}"
    return True, f"existen los {len(citados)} archivos que cita"



def puertos_documentados():
    """ENT-5: cada puerto publicado por la composición aparece en el README."""
    datos = configuracion()
    readme = leer("README.md")
    if datos is None or readme is None:
        return False, "no se pudo leer la composicion o el README"
    publicados = []
    for servicio in datos["services"].values():
        for puerto in servicio.get("ports", []):
            publicado = str(puerto.get("published", "")).strip()
            if publicado and publicado not in publicados:
                publicados.append(publicado)
    sin_doc = [puerto for puerto in publicados if puerto not in readme]
    if sin_doc:
        return False, f"puertos sin documentar: {sin_doc}"
    return True, f"el README documenta los puertos {publicados}"


def revision_valida():
    """ENT-6: el registro de la verificación cruzada tiene el formato acordado.

    Dos reglas además del formato: todo criterio en FALLA debe tener al menos un
    hallazgo que lo cite —un fallo sin explicación no le sirve al autor— y, si no
    hubo hallazgos, el archivo debe decirlo con la frase "Sin hallazgos".
    """
    texto = leer(RUTA_REVISION)
    if texto is None:
        return False, f"no existe {RUTA_REVISION}"
    errores = []
    for campo in ("Revisor", "Repositorio revisado", "Fecha"):
        if not re.search(rf"^{campo}: .+$", texto, re.MULTILINE):
            errores.append(f"falta '{campo}:'")
    if "Se siguió únicamente: README.md" not in texto:
        errores.append("falta 'Se siguió únicamente: README.md'")
    estados = {}
    for criterio in CRITERIOS:
        # El criterio puede llevar su descripción entre paréntesis, que es la
        # forma de la plantilla: "- VC-1 (clon limpio): PASA - evidencia".
        encontrado = re.search(rf"^- {criterio}(?: \([^)]*\))?: (\w+) - .+$", texto, re.M)
        if not encontrado or encontrado.group(1) not in ESTADOS:
            errores.append(f"{criterio} sin resultado PASA o FALLA")
        else:
            estados[criterio] = encontrado.group(1)

    hallazgos = re.findall(
        r"^- Hallazgo \d+ \((VC-\d)\): .+\n  Decisión: (\w+) - .+$",
        texto,
        re.MULTILINE,
    )
    for _, decision in hallazgos:
        if decision not in DECISIONES:
            errores.append(f"decision invalida: {decision}")
    citados = {criterio for criterio, _ in hallazgos}
    for criterio, estado in estados.items():
        if estado == "FALLA" and criterio not in citados:
            errores.append(f"{criterio} falla y no tiene hallazgo")
    if "Sin hallazgos" not in texto and not hallazgos:
        errores.append("sin hallazgos ni la frase 'Sin hallazgos'")
    if errores:
        return False, "; ".join(errores)
    return True, f"{len(estados)} criterios y {len(hallazgos)} hallazgos"


def sin_secretos():
    """ENT-7: el buscador de secretos de la lección anterior termina bien."""
    r = subprocess.run(
        [sys.executable, "buscar_secretos.py"],
        capture_output=True,
        text=True,
    )
    ultima = r.stdout.strip().splitlines()[-1] if r.stdout else ""
    return r.returncode == 0, ultima or "buscar_secretos.py fallo"


COMPROBACIONES = [
    ("ENT-1", "composicion con dos servicios", composicion_valida),
    ("ENT-2", "README con las secciones", readme_con_secciones),
    ("ENT-3", "variables explicadas", variables_documentadas),
    ("ENT-4", "archivos citados existen", archivos_existentes),
    ("ENT-5", "puertos documentados", puertos_documentados),
    ("ENT-6", "verificacion cruzada registrada", revision_valida),
    ("ENT-7", "sin secretos", sin_secretos),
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

