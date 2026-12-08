"""Ejecuta la imagen del hotel y comprueba su comportamiento (CMID 23490).

Arranca un contenedor de la imagen con un nombre propio, ejecuta seis
comprobaciones y lo elimina siempre al terminar, incluso si algo falla:

- IMG-1 la imagen existe;
- IMG-2 el contenedor responde en /salud;
- IMG-3 el proceso no corre como administrador;
- IMG-4 la carpeta de trabajo no tiene .env ni .git;
- IMG-5 la tabla de casos de ``casos.py`` pasa contra el contenedor;
- IMG-6 Docker declara el contenedor sano.

El contenedor de prueba publica el puerto 8099 para no chocar con el servicio
local ni con la composición, recibe las variables de ``.env`` (con ``--env-file``)
y monta un volumen propio para el índice: así los embeddings se generan una vez
y los casos con respuesta real no dependen de que la imagen traiga el índice.

Uso:
    python verificar_imagen.py hotel-amaru/api:0.1
"""

import subprocess
import sys
import time
from pathlib import Path

import httpx2

from casos import CASOS, ejecutar_caso

IMAGEN = sys.argv[1] if len(sys.argv) > 1 else "hotel-amaru/api:0.1"
NOMBRE = "verificacion-imagen"
VOLUMEN = "volumen-verificacion-imagen"
PUERTO = 8099
BASE = f"http://127.0.0.1:{PUERTO}"


def docker(*args):
    """Ejecuta un comando de Docker y devuelve (codigo, salida)."""
    r = subprocess.run(["docker", *args], capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def arrancar():
    """Arranca el contenedor de prueba con el .env local y el volumen del índice."""
    argumentos = [
        "run",
        "-d",
        "--name",
        NOMBRE,
        "-p",
        f"{PUERTO}:8000",
        "-v",
        f"{VOLUMEN}:/app/vectorstore",
    ]
    if Path(".env").exists():
        argumentos += ["--env-file", ".env"]
    argumentos.append(IMAGEN)
    docker(*argumentos)


def esperar(url, segundos=20):
    """Espera a que ``url`` responda 200; devuelve si lo logró."""
    limite = time.time() + segundos
    while time.time() < limite:
        try:
            if httpx2.get(url, timeout=2).status_code == 200:
                return True
        except httpx2.HTTPError:
            pass
        time.sleep(0.5)
    return False


def existe_imagen():
    """IMG-1: la imagen indicada está construida."""
    codigo, _ = docker("image", "inspect", IMAGEN)
    if codigo != 0:
        return False, f"no existe la imagen {IMAGEN}"
    return True, f"imagen {IMAGEN}"


def responde_salud():
    """IMG-2: el servicio publicado responde en /salud."""
    esperado = esperar(BASE + "/salud")
    return esperado, f"GET /salud en el puerto {PUERTO}"


def usuario_comun():
    """IMG-3: el proceso del contenedor no es el usuario 0."""
    _, uid = docker("exec", NOMBRE, "id", "-u")
    return uid != "0", f"uid del proceso: {uid}"


def sin_claves():
    """IMG-4: la carpeta de trabajo no contiene .env ni .git."""
    _, listado = docker("exec", NOMBRE, "ls", "-a", "/app")
    archivos = listado.split()
    ok = ".env" not in archivos and ".git" not in archivos
    return ok, f"contenido de /app: {archivos}"


def casos_pasan():
    """IMG-5: la tabla de casos del hotel pasa completa contra el contenedor."""
    with httpx2.Client(base_url=BASE, timeout=60) as cliente:
        resultados = [ejecutar_caso(cliente, caso) for caso in CASOS]
    bien = sum(1 for ok, _, _ in resultados if ok)
    return bien == len(CASOS), f"{bien} de {len(CASOS)} casos"


def con_salud():
    """IMG-6: Docker marca el contenedor como sano."""
    plantilla = (
        "{{if .State.Health}}{{.State.Health.Status}}"
        "{{else}}sin healthcheck{{end}}"
    )
    estado = "sin healthcheck"
    for _ in range(30):
        _, estado = docker("inspect", "-f", plantilla, NOMBRE)
        if estado in ("healthy", "sin healthcheck"):
            break
        time.sleep(1)
    return estado == "healthy", f"estado de salud: {estado}"


COMPROBACIONES = [
    ("IMG-1", "la imagen existe", existe_imagen),
    ("IMG-2", "el contenedor responde en /salud", responde_salud),
    ("IMG-3", "no corre como administrador", usuario_comun),
    ("IMG-4", "sin claves ni git dentro", sin_claves),
    ("IMG-5", "la tabla de casos pasa", casos_pasan),
    ("IMG-6", "el contenedor se declara sano", con_salud),
]


def ejecutar():
    """Recorre las comprobaciones y deja el contenedor borrado al salir."""
    cumplidas = 0
    try:
        docker("rm", "-f", NOMBRE)
        for i, (id_, descripcion, prueba) in enumerate(COMPROBACIONES):
            if i == 1:
                arrancar()
            try:
                ok, evidencia = prueba()
            except Exception as error:  # noqa: BLE001 - se informa, no se propaga
                ok, evidencia = False, f"error: {error!r}"
            estado = "PASA " if ok else "FALLA"
            print(f"{estado} {id_} {descripcion} -> {evidencia}")
            cumplidas += 1 if ok else 0
            if i == 0 and not ok:
                break
    finally:
        docker("rm", "-f", NOMBRE)
    total = len(COMPROBACIONES)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return cumplidas == total


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
