"""Genera docs/registro_ejecucion.md con la evidencia de una corrida (U3.4-07).

Lo que una máquina puede medir no se escribe a mano, y lo que requiere criterio
no se automatiza. Por eso el documento tiene dos zonas: la automática, que este
script reescribe en cada ejecución, y la manual, que nunca toca. Las marcas
``AUTO:INICIO`` y ``AUTO:FIN`` delimitan la primera.

El script se niega a escribir en dos casos: si la solución no responde (no hay
ejecución que registrar) y si el texto final tiene forma de secreto.

Uso, desde la raíz del repositorio y con la composición levantada:
    python registrar_ejecucion.py
"""

import datetime
import json
import platform
import re
import subprocess
import sys
from pathlib import Path

import httpx2

import ejecutar_escenarios as ee
from buscar_secretos import ASIGNACION, CLAVE_GOOGLE
from escenarios import ESCENARIOS

REGISTRO = Path("docs/registro_ejecucion.md")
BITACORA = Path("docs/bitacora_ajustes.md")
INICIO = "<!-- AUTO:INICIO -->"
FIN = "<!-- AUTO:FIN -->"

# Lo declara una persona, no el script: cada pieza es "real" o "simulado".
# Declarar real lo simulado convertiría el registro en una afirmación falsa.
# La fila del modelo no está aquí: se le pregunta a la API, que es la única que
# sabe qué está atendiendo (simulado, respaldo o real).
COMPONENTES = [
    ("Interfaz web", "real", "contenedor hotel-amaru/interfaz:0.1"),
    ("API", "real", "contenedor hotel-amaru/api:0.1"),
    (
        "Recuperación",
        "real",
        "índice Chroma persistido en vectorstore/, embeddings de Gemini",
    ),
    ("Catálogo del corpus", "real", "datos/corpus_hotel/*.md"),
]

DETALLE_MODELO = {
    "simulado": "ModeloSimulado, sin red ni cuota",
    "respaldo": "ModeloRespaldo, porque el modelo real no esta disponible",
    "real": "modelo real de Gemini",
    "ninguno": "ningun modelo disponible",
}

PARTE_MANUAL = """## Qué se observó

[COMPLETAR] Lo que viste al ejecutar y que las cifras no dicen.

## Qué no se probó

[COMPLETAR] Lo que esta ejecución no demuestra, en una o dos frases.

## Siguiente paso

[COMPLETAR] Una sola acción concreta para la próxima iteración.
"""


def comando(*args):
    """Ejecuta un programa y devuelve su código de salida y su salida completa."""
    resultado = subprocess.run(args, capture_output=True, text=True)
    return resultado.returncode, (resultado.stdout + resultado.stderr).strip()


# Documentos que no forman parte de lo que se ejecuta. El registro se excluye a
# sí mismo porque escribirlo es el acto de confirmarlo; TODO.md es el cuaderno de
# trabajo y cambia al cerrar cada actividad, sin tocar una línea de código.
FUERA_DEL_REGISTRO = (REGISTRO, Path("TODO.md"))


def commit_del_codigo():
    """Hash del commit y si hay cambios sin confirmar, sin contar el cuaderno."""
    codigo, hash_corto = comando("git", "rev-parse", "--short", "HEAD")
    if codigo != 0:
        return "sin repositorio git"

    exclusiones = [f":!{ruta}" for ruta in FUERA_DEL_REGISTRO]
    _, cambios = comando(
        "git", "status", "--porcelain", "--", ".", *exclusiones
    )
    estado = "con cambios sin confirmar" if cambios else "sin cambios"
    return f"{hash_corto} ({estado})"


def imagenes():
    """Qué imágenes corren en la composición y cómo están."""
    _, texto = comando("docker", "compose", "ps", "--format", "json")
    filas = [json.loads(linea) for linea in texto.splitlines() if linea]
    return ", ".join(
        f"{fila['Image']} ({fila['Health'] or fila['State']})" for fila in filas
    )


def pruebas():
    """Cuántas pruebas pasan y cuántas fallan en la suite completa."""
    _, texto = comando(sys.executable, "-m", "pytest", "-q")
    pasan = re.search(r"(\d+) passed", texto)
    fallan = re.search(r"(\d+) failed", texto)
    return (
        int(pasan.group(1)) if pasan else 0,
        int(fallan.group(1)) if fallan else 0,
    )


def iteraciones():
    """Filas de la bitácora y cuántas se conservaron."""
    if not BITACORA.exists():
        return 0, 0

    filas = [
        linea
        for linea in BITACORA.read_text(encoding="utf-8").splitlines()
        if linea.startswith("| ") and linea[2].isdigit()
    ]
    conservadas = sum(1 for linea in filas if "| conservar |" in linea)
    return len(filas), conservadas


def modelo_activo():
    """Pregunta a la API qué modelo atiende: no lo declara el script."""
    try:
        datos = httpx2.get(ee.DESTINOS["api"] + "/salud", timeout=5).json()
    except (httpx2.HTTPError, ValueError):
        return "desconocido"
    return datos.get("modelo_activo", "desconocido")


def zona_automatica():
    """Arma la zona automática con lo medido en este momento."""
    resultados = ee.correr("interfaz")
    cumplidos = sum(1 for resultado in resultados if not resultado["motivos"])
    pasan, fallan = pruebas()
    hechas, conservadas = iteraciones()
    ahora = datetime.datetime.now(datetime.timezone.utc)

    modelo = modelo_activo()
    filas = COMPONENTES + [("Modelo", modelo, DETALLE_MODELO.get(modelo, "no se pudo consultar"))]

    lineas = [
        "## Ejecución",
        "",
        "| Campo | Valor |",
        "|---|---|",
        f"| Fecha (UTC) | {ahora:%Y-%m-%d %H:%M:%S} |",
        f"| Commit del código | {commit_del_codigo()} |",
        f"| Python | {platform.python_version()} |",
        f"| Imágenes | {imagenes()} |",
        "",
        "## Componentes",
        "",
        "| Componente | Modo | Detalle |",
        "|---|---|---|",
    ]
    lineas += [f"| {componente} | {modo} | {detalle} |" for componente, modo, detalle in filas]
    lineas += [
        "",
        "## Resultados",
        "",
        f"- Escenarios: {cumplidos} de {len(resultados)} cumplidos (por la interfaz).",
        f"- Pruebas automáticas: {pasan} pasan, {fallan} fallan.",
        f"- Ajustes: {hechas} iteraciones, {conservadas} conservadas "
        "(ver docs/bitacora_ajustes.md).",
        "",
        "| Escenario | Categoría | Resultado |",
        "|---|---|---|",
    ]
    for resultado in resultados:
        veredicto = (
            "pasa" if not resultado["motivos"] else "; ".join(resultado["motivos"])
        )
        lineas.append(
            f"| {resultado['id']} | {resultado['categoria']} | {veredicto} |"
        )
    return "\n".join(lineas)



def con_forma_de_secreto(texto):
    """True si el texto contiene una clave de Google o una asignación con pinta."""
    return bool(CLAVE_GOOGLE.search(texto) or ASIGNACION.search(texto))


def armar(zona, previo):
    """Reemplaza solo la zona automática; conserva todo lo escrito a mano."""
    if previo and INICIO in previo and FIN in previo:
        antes, _, resto = previo.partition(INICIO)
        _, _, despues = resto.partition(FIN)
        return f"{antes}{INICIO}\n{zona}\n{FIN}{despues}"

    return (
        "# Registro de ejecución\n\n"
        f"{INICIO}\n{zona}\n{FIN}\n\n{PARTE_MANUAL}"
    )


def main():
    try:
        httpx2.get(ee.DESTINOS["interfaz"] + "/salud", timeout=5)
    except httpx2.HTTPError:
        print("La solución no responde: ejecuta docker compose up -d")
        return 1

    zona = zona_automatica()
    previo = REGISTRO.read_text(encoding="utf-8") if REGISTRO.exists() else ""
    texto = armar(zona, previo)

    if con_forma_de_secreto(texto):
        print("El registro tiene forma de secreto: no se escribio.")
        return 1

    REGISTRO.write_text(texto, encoding="utf-8")
    print(f"Registro escrito en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

