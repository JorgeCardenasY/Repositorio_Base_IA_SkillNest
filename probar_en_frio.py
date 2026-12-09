"""Sigue el README al pie de la letra sobre un clon limpio.

Uso, desde la raíz del repositorio y con todo guardado en git:

    python probar_en_frio.py

Un clon solo recibe lo que está en un commit. Si el README o el archivo de
requisitos se quedó sin guardar, esto lo dice, aunque el verificador del README
apruebe: ese lee la carpeta de trabajo, este lee lo que de verdad llegaría.

Cinco pasos: FRIO-1 el clon llega, FRIO-2 la instalación del README termina,
FRIO-3 las pruebas pasan, FRIO-4 el servicio arranca sin Docker y FRIO-5 la
consulta responde lo que el README promete.

Desviaciones respecto de la lección 25340, todas por el proyecto que se prueba:

- El clon se instala con el entorno que ya está montado, no con uno nuevo.
  Crear un entorno aislado obliga a descargar cuarenta ruedas, y lo que este
  paso debe cazar es que el clon traiga ``requirements-dev.txt``: el comando se
  ejecuta en el clon, así que un archivo ausente falla igual. Las líneas que no
  se ejecutan —``git clone``, la creación del entorno y su activación— se
  nombran en la evidencia; el lector las da por hechas al llegar aquí.
- El puerto sale del comando de arranque del README (``--port``), no de una
  constante: si el README cambia el puerto, la prueba lo sigue.
- La consulta comprueba la rama que toca: con ``GEMINI_API_KEY`` en el entorno,
  el servicio responde 200 con fuentes; sin clave, arranca igual, ``/salud`` lo
  informa y ``/consulta`` falla por falta de clave, que es lo que el README
  documenta en problemas frecuentes.
"""

import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import textwrap
import time
import urllib.error
import urllib.request
from pathlib import Path

from verificar_readme import README, cuerpo_de

WINDOWS = os.name == "nt"
PUERTO_POR_OMISION = 8000
PREGUNTA = "¿Hasta qué hora es el check-out?"
# Líneas del README que describen lo que el lector ya hizo o que no se pueden
# repetir desde aquí: el clon ya existe y el entorno ya está activo.
YA_HECHO = (
    "git clone",
    "python -m venv",
    "source ",
    ".\\venv",
    "venv\\Scripts",
)


def bloques_de(texto, clave):
    """Los bloques de código de una sección, sin comentarios ni vacías."""
    bloques = []
    for bloque in cuerpo_de(texto, clave).split("```")[1::2]:
        lineas = [linea.strip() for linea in bloque.splitlines()[1:]]
        lineas = [l for l in lineas if l and not l.startswith("#")]
        if lineas:
            bloques.append(lineas)
    return bloques


def lineas_de_codigo(texto, clave, contiene=None):
    """Líneas del primer bloque de la sección que cumple la condición."""
    for lineas in bloques_de(texto, clave):
        if contiene is None or any(contiene in l for l in lineas):
            return lineas
    return []


def ejecutar(orden, carpeta, entorno):
    """Ejecuta un comando del README y devuelve su código y su última línea."""
    corrida = subprocess.run(
        orden,
        shell=True,
        cwd=carpeta,
        env=entorno,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    texto = corrida.stdout + corrida.stderr
    salida = [l for l in texto.splitlines() if l.strip()]
    return corrida.returncode, (salida[-1][:110] if salida else "")


def detener(proceso):
    """Cierra el servicio y todo lo que arrancó para dejarlo en marcha."""
    if WINDOWS:
        subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(proceso.pid)],
            capture_output=True,
        )
    else:
        proceso.terminate()
    proceso.wait(timeout=15)


def puerto_libre(puerto):
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", puerto)) != 0


def pedir(puerto, ruta, cuerpo=None):
    """Devuelve (código, respuesta) sin lanzar por un error HTTP."""
    datos = json.dumps(cuerpo).encode() if cuerpo else None
    peticion = urllib.request.Request(
        f"http://127.0.0.1:{puerto}{ruta}",
        data=datos,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(peticion, timeout=5) as respuesta:
            return respuesta.status, json.load(respuesta)
    except urllib.error.HTTPError as error:
        texto = error.read().decode("utf-8", "replace")
        try:
            return error.code, json.loads(texto)
        except ValueError:
            return error.code, texto


def esperar_salud(puerto):
    """Espera hasta veinte segundos a que el servicio diga cómo está."""
    for _ in range(40):
        try:
            return pedir(puerto, "/salud")
        except OSError:
            time.sleep(0.5)
    return None, None


def entorno_del_clon():
    """El entorno activo, sin PYTHONPATH: el clon no hereda la carpeta."""
    entorno = dict(os.environ)
    binario = str(Path(sys.executable).parent)
    entorno["PATH"] = f"{binario}{os.pathsep}" + entorno["PATH"]
    entorno.pop("PYTHONPATH", None)
    entorno.pop("VIRTUAL_ENV", None)
    entorno["PYTHONUTF8"] = "1"
    return entorno


def paso(resultados, id_, nombre, ok, evidencia):
    """Imprime una línea por paso y la guarda para contar al final."""
    resultados.append((id_, nombre, ok, evidencia))
    marca = "PASA " if ok else "FALLA"
    linea = f"{marca} {id_} {nombre} -> {evidencia}"
    print(textwrap.fill(linea, 70, subsequent_indent="      "))
    return ok


def instalacion(resultados, texto, clon, entorno):
    """FRIO-2: los comandos de instalación del README, dentro del clon."""
    todas = [l for bloque in bloques_de(texto, "instalacion") for l in bloque]
    ordenes = [o for o in todas if not o.startswith(YA_HECHO)]
    if not ordenes:
        return paso(
            resultados, "FRIO-2", "instalacion", False,
            "el README no trae comandos de instalacion",
        )
    for orden in ordenes:
        codigo, ultima = ejecutar(orden, clon, entorno)
        if codigo != 0:
            return paso(
                resultados, "FRIO-2", "instalacion", False,
                f"{orden!r} termina con {codigo}: {ultima}",
            )
    detalle = (
        f"; {len(todas) - len(ordenes)} se dan por hechas"
        if len(todas) - len(ordenes)
        else ""
    )
    return paso(
        resultados, "FRIO-2", "instalacion", True,
        f"{len(ordenes)} comandos del README terminaron bien{detalle}",
    )


def pruebas(resultados, texto, clon, entorno):
    """FRIO-3: el comando de pruebas que documenta el README."""
    ordenes = [l for bloque in bloques_de(texto, "pruebas") for l in bloque]
    orden = next(
        (
            l for l in ordenes
            if l.startswith(("pytest", "python -m pytest"))
        ),
        "",
    )
    if not orden:
        return paso(
            resultados, "FRIO-3", "pruebas", False,
            "el README no dice como ejecutar las pruebas",
        )
    codigo, ultima = ejecutar(orden, clon, entorno)
    return paso(resultados, "FRIO-3", "pruebas", codigo == 0, ultima)


def consulta(resultados, puerto, entorno, registro):
    """FRIO-5: la rama que toca, según haya clave en el entorno o no."""
    codigo, respuesta = pedir(puerto, "/consulta", {"pregunta": PREGUNTA})
    if entorno.get("GEMINI_API_KEY"):
        fuentes = []
        if isinstance(respuesta, dict):
            fuentes = respuesta.get("fuentes", [])
        paso(
            resultados, "FRIO-5", "consulta",
            codigo == 200 and bool(fuentes),
            f"{codigo} con fuentes {fuentes}",
        )
        return
    traza = registro.read_text(encoding="utf-8", errors="replace")
    explica = "GEMINI_API_KEY" in traza
    paso(
        resultados, "FRIO-5", "consulta",
        codigo != 200 and explica,
        (
            f"sin clave: {codigo}, y el registro nombra GEMINI_API_KEY"
            if explica
            else f"sin clave: {codigo}, y el registro no dice por que"
        ),
    )


def arranque(resultados, texto, clon, entorno, tmp):
    """FRIO-4 y FRIO-5: el servicio que el README levanta sin Docker."""
    ordenes = lineas_de_codigo(texto, "arrancar", "uvicorn")
    if not ordenes:
        paso(
            resultados, "FRIO-4", "arranque", False,
            "el README no dice como arrancar sin Docker",
        )
        return
    orden = ordenes[0]
    puerto = re.search(r"--port +(\d+)", orden)
    puerto = int(puerto.group(1)) if puerto else PUERTO_POR_OMISION
    if not puerto_libre(puerto):
        paso(
            resultados, "FRIO-4", "arranque", False,
            f"el puerto {puerto} esta ocupado; deten lo que lo usa: "
            "docker compose down",
        )
        return
    registro = tmp / "servicio.log"
    with registro.open("w", encoding="utf-8") as salida:
        servidor = subprocess.Popen(
            orden if WINDOWS else "exec " + orden,
            shell=True,
            cwd=clon,
            env=entorno,
            stdout=salida,
            stderr=subprocess.STDOUT,
        )
    try:
        codigo, salud = esperar_salud(puerto)
        if not paso(
            resultados, "FRIO-4", "arranque", codigo == 200,
            f"/salud responde {codigo} {salud}" if codigo else
            "el servicio no respondio en veinte segundos",
        ):
            return
        consulta(resultados, puerto, entorno, registro)
    finally:
        detener(servidor)


def recorrido(resultados):
    """Los cinco pasos, sobre un clon temporal que se borra al terminar."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        clon = Path(tmp) / "proyecto"
        copia = subprocess.run(
            ["git", "clone", "--quiet", ".", str(clon)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        archivos = subprocess.run(
            ["git", "ls-files"],
            cwd=clon,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        ).stdout.split()
        if not paso(
            resultados, "FRIO-1", "clon limpio",
            copia.returncode == 0 and bool(archivos),
            f"{len(archivos)} archivos llegan desde git",
        ):
            return
        texto = (clon / README).read_text(encoding="utf-8")
        entorno = entorno_del_clon()
        if not instalacion(resultados, texto, clon, entorno):
            return
        if not pruebas(resultados, texto, clon, entorno):
            return
        arranque(resultados, texto, clon, entorno, Path(tmp))


def main():
    resultados = []
    recorrido(resultados)
    cumplidas = sum(ok for _, _, ok, _ in resultados)
    print(f"\n{cumplidas} de {len(resultados)} pasos cumplidos")
    return 0 if resultados and all(ok for _, _, ok, _ in resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
