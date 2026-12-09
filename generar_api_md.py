"""Genera ``docs/api.md`` ejecutando cada ejemplo contra la aplicación.

Uso, desde la raíz del repositorio:

    python generar_api_md.py              # escribe docs/api.md
    python generar_api_md.py --comprobar  # falla si el documento no está al día

Las cuatro primeras preguntas de quien usa un endpoint —qué hace, cómo se llama,
qué recibe y qué devuelve— se leen de ``app.openapi()``, que FastAPI construye
del código. Las dos últimas —cómo se ve y qué hago si falla— salen de ejecutar
los ejemplos de ``ejemplos_api.py`` contra la aplicación en memoria, sin
levantar el servicio y sin clave.

Desviaciones conscientes respecto de la lección 25341, todas por este proyecto:

- El formato común de error se llama ``Error`` aquí, no ``ErrorRespuesta``.
- ``ruta_de`` asocia ``/documentos/03_horarios.md`` a ``/documentos/{nombre}``;
  es la única operación del servicio con parámetro de ruta.
- ``AVISOS`` agrega una nota a la operación que no tiene ejemplo de éxito: la
  consulta necesita clave e índice, y el documento lo dice en lugar de callarlo.
- ``--comprobar`` distingue «no está al día» de «todavía no existe», que son dos
  problemas distintos para quien lee la salida.
"""

import contextlib
import json
import os
import sys
from pathlib import Path

from fastapi.testclient import TestClient

from ejemplos_api import EJEMPLOS, SALUD_CAMPOS
from servicio import logica
from servicio.main import app

SALIDA = Path("docs/api.md")
BASE = "http://127.0.0.1:8000"
CORRECTA = "Respuesta correcta."
AVISOS = {
    "/consulta": (
        "El caso de éxito de esta operación necesita `GEMINI_API_KEY` y el "
        "índice de `vectorstore/`; sin ellos no se puede ejecutar, así que "
        "aquí se documentan sus errores de validación, que no dependen de la "
        "clave."
    ),
}


def regla(esquema):
    """Resume las restricciones de un campo en una frase corta."""
    partes = []
    if "minLength" in esquema and "maxLength" in esquema:
        minimo, maximo = esquema["minLength"], esquema["maxLength"]
        partes.append(f"{minimo} a {maximo} caracteres")
    if "pattern" in esquema:
        partes.append(f"formato `{esquema['pattern']}`")
    return ", ".join(partes) or "sin restriccion"


def esquema_de(spec, ref):
    """El esquema del contrato al que apunta una referencia ``$ref``."""
    return spec["components"]["schemas"][ref.rsplit("/", 1)[1]]


def curl(ej):
    """El comando que repite el ejemplo a mano, contra el servicio en marcha."""
    orden = f"curl -s {BASE}{ej['ruta']}"
    if "json" in ej:
        cuerpo = json.dumps(ej["json"], ensure_ascii=False)
        orden = (
            f"curl -s -X {ej['metodo']} {BASE}{ej['ruta']} \\\n"
            '  -H "Content-Type: application/json" \\\n'
            f"  -d '{cuerpo}'"
        )
    return orden


def ejecutar(cliente, ej):
    """El estado y el cuerpo que el servicio devuelve para ese ejemplo.

    Si el ejemplo declara variables de entorno, se fijan durante la petición y se
    restauran al salir: un ejemplo con ``MODELO_ACTIVO=real`` no contamina a los
    siguientes.
    """
    with con_entorno(ej.get("entorno", {})):
        respuesta = cliente.request(ej["metodo"], ej["ruta"], json=ej.get("json"))
    return respuesta.status_code, respuesta.json()


@contextlib.contextmanager
def con_entorno(entorno):
    """Fija variables de entorno y las deja como estaban al salir."""
    antes = {nombre: os.environ.get(nombre) for nombre in entorno}
    for nombre, valor in entorno.items():
        if valor is None:
            os.environ.pop(nombre, None)
        else:
            os.environ[nombre] = valor
    try:
        yield
    finally:
        for nombre, valor in antes.items():
            if valor is None:
                os.environ.pop(nombre, None)
            else:
                os.environ[nombre] = valor


def condicion(ej):
    """La frase que dice con qué variables se obtiene ese ejemplo, o ``None``."""
    partes = [
        f"sin `{nombre}`" if valor is None else f"con `{nombre}={valor}`"
        for nombre, valor in ej.get("entorno", {}).items()
    ]
    if not partes:
        return None
    if len(partes) == 1:
        return f"Se obtiene arrancando el servicio {partes[0]}."
    return f"Se obtiene arrancando el servicio {', '.join(partes[:-1])} y {partes[-1]}."


def python_de(ej):
    """El mismo ejemplo como una línea de Python, sin comillas simples."""
    url = f"{BASE}{ej['ruta']}"
    if "json" in ej:
        llamada = f"httpx2.post('{url}', json={ej['json']!r})"
    else:
        llamada = f"httpx2.get('{url}')"
    return (
        'python -c "import httpx2; '
        f'r = {llamada}; print(r.status_code, r.json())"'
    )


def datos_extra(ruta):
    """Tablas que el contrato no trae y quien usa la API necesita.

    Los documentos salen del catálogo del servicio, no de una lista escrita
    aparte: si mañana se agrega uno al corpus, la referencia lo muestra.
    """
    if ruta == "/salud":
        lineas = ["**Campos de la respuesta**", "", "| Campo | Significado |"]
        lineas.append("|-------|-------------|")
        for nombre, texto in SALUD_CAMPOS.items():
            lineas.append(f"| `{nombre}` | {texto} |")
        return lineas + [""]
    if ruta == "/documentos/{nombre}":
        lineas = [
            "**Documentos que existen**",
            "",
            "| Nombre | Título | Sección |",
            "|--------|--------|---------|",
        ]
        for documento in logica.listar_documentos():
            lineas.append(
                f"| `{documento['nombre']}` | {documento['titulo']} | "
                f"{documento['seccion']} |"
            )
        return lineas + ["", "Un nombre con el formato correcto que no esté en la "
                         "tabla responde 404; uno con otro formato responde 422.", ""]
    return []


def ruta_de(ejemplo_ruta):
    """``/documentos/03_horarios.md`` se documenta bajo ``/documentos/{nombre}``."""
    if ejemplo_ruta.startswith("/documentos/"):
        return "/documentos/{nombre}"
    return ejemplo_ruta



def seccion_ejemplo(cliente, ej):
    """La petición del ejemplo y la respuesta que produce ahora mismo."""
    estado, cuerpo = ejecutar(cliente, ej)
    texto = json.dumps(cuerpo, ensure_ascii=False, indent=2)
    lineas = [f"#### {ej['id']}. {ej['titulo']}", ""]
    if condicion(ej):
        lineas += [condicion(ej), ""]
    lineas += [
        "```",
        curl(ej),
        "```",
        "",
        "En Windows PowerShell, o si prefieres Python:",
        "",
        "```",
        python_de(ej),
        "```",
        "",
        f"Respuesta: estado **{estado}**.",
        "",
        "```json",
        texto,
        "```",
        "",
    ]
    return lineas


def seccion_operacion(cliente, spec, metodo, ruta, op):
    """Todo lo de una operación: contrato, estados y sus ejemplos."""
    lineas = [f"## {metodo.upper()} {ruta}", "", op["summary"] + ".", ""]
    if op.get("description"):
        lineas += [op["description"], ""]
    if ruta in AVISOS:
        lineas += [f"> {AVISOS[ruta]}", ""]
    for parametro in op.get("parameters", []):
        lineas += [
            "**Parámetro de ruta**",
            "",
            "| Nombre | Regla | Descripción |",
            "|--------|-------|-------------|",
            f"| `{parametro['name']}` | {regla(parametro['schema'])} | "
            f"{parametro['description']} |",
            "",
        ]
    if "requestBody" in op:
        contenido = op["requestBody"]["content"]["application/json"]
        campos = esquema_de(spec, contenido["schema"]["$ref"])["properties"]
        lineas += [
            "**Cuerpo (JSON)**",
            "",
            "| Campo | Regla | Descripción |",
            "|-------|-------|-------------|",
        ]
        for nombre, esquema in campos.items():
            lineas.append(
                f"| `{nombre}` | {regla(esquema)} | {esquema['description']} |"
            )
        lineas.append("")
    lineas += datos_extra(ruta)
    lineas += [
        "**Respuestas**",
        "",
        "| Estado | Significado |",
        "|--------|-------------|",
    ]
    for codigo, respuesta in op["responses"].items():
        texto = CORRECTA if codigo == "200" else respuesta["description"]
        lineas.append(f"| {codigo} | {texto} |")
    lineas += ["", "**Ejemplos**", ""]
    for ej in EJEMPLOS:
        es_esta = ej["metodo"] == metodo.upper()
        if es_esta and ruta_de(ej["ruta"]) == ruta:
            lineas += seccion_ejemplo(cliente, ej)
    return lineas


def seccion_errores(spec):
    """El formato común de los errores, campo por campo, leído del contrato."""
    campos = esquema_de(spec, "#/components/schemas/Error")
    lineas = [
        "## Formato de los errores",
        "",
        "Todos los errores del servicio tienen la misma forma:",
        "",
        "| Campo | Descripción |",
        "|-------|-------------|",
    ]
    for nombre, esquema in campos["properties"].items():
        lineas.append(f"| `{nombre}` | {esquema['description']} |")
    return lineas + [""]


def sin_ejemplos(spec):
    """Operaciones del servicio que ningún ejemplo ilustra."""
    cubiertas = {(ej["metodo"], ruta_de(ej["ruta"])) for ej in EJEMPLOS}
    return [
        f"{metodo.upper()} {ruta}"
        for ruta, metodos in spec["paths"].items()
        for metodo in metodos
        if (metodo.upper(), ruta) not in cubiertas
    ]


def documento():
    """El texto completo de ``docs/api.md``, generado ahora mismo."""
    cliente = TestClient(app, raise_server_exceptions=False)
    spec = app.openapi()
    info = spec["info"]
    lineas = [
        "# Referencia de la API",
        "",
        f"{info['title']}, versión {info['version']}.",
        "",
        info["description"],
        "",
        "Generado por `generar_api_md.py`: cada respuesta es la que el servicio "
        "devuelve. No se edita a mano.",
        "",
        f"Dirección base: {BASE}",
        "",
    ]
    for ruta, metodos in spec["paths"].items():
        for metodo, op in metodos.items():
            lineas += seccion_operacion(cliente, spec, metodo, ruta, op)
    lineas += seccion_errores(spec)
    return "\n".join(lineas)


def main(argumentos):
    faltan = sin_ejemplos(app.openapi())
    if faltan:
        print("sin ejemplos: " + ", ".join(faltan))
        return 1
    texto = documento()
    if "--comprobar" in argumentos:
        if not SALIDA.exists():
            print(f"no existe {SALIDA}: ejecuta python generar_api_md.py")
            return 1
        actual = SALIDA.read_text(encoding="utf-8")
        if actual != texto:
            print(f"{SALIDA} esta desactualizado: ejecuta python generar_api_md.py")
            return 1
        print(f"{SALIDA} esta al dia con el servicio")
        return 0
    SALIDA.write_text(texto, encoding="utf-8")
    print(f"escrito {SALIDA}: {len(EJEMPLOS)} ejemplos ejecutados")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

