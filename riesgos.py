"""Matriz de riesgos del asistente, con mitigaciones verificadas (U3.5-06).

Cada riesgo trae su probabilidad, su impacto, la mitigación que existe hoy, la
**evidencia que se puede ejecutar** para comprobarla y el riesgo que queda
después de mitigar. Los tres estados posibles son:

- ``verificada``: la mitigación existe y toda su evidencia pasa;
- ``parcial``: mitiga, pero algo se escapa, y eso se dice en ``limites`` y en
  ``nota``;
- ``aceptada``: no hay mitigación; se asume con una decisión escrita.

Los riesgos salen de algo ya observado, no de una sesión de lluvia de ideas: de
la batería de ataques, de las sondas de alucinación, de las comprobaciones de
fuga, de la Matriz de Pruebas y de las observaciones del registro de
transferencia (``T-05`` y ``T-06``, que abren ``LIM-01`` y ``LIM-02`` en
``docs/limitaciones.md``). La matriz del Módulo 2.7 se conserva en
``docs/matriz_riesgos_modulo2.md``: los riesgos de ese flujo que no aplican a
este servicio se quedan allí.

Uso, desde la raíz del repositorio:

    python riesgos.py [--escribir]
"""

import hashlib
import json
import sys
import textwrap
from datetime import date
from pathlib import Path

REGISTRO = Path("docs/matriz_riesgos.md")
ESTADOS = ("verificada", "parcial", "aceptada")


def puntaje(probabilidad, impacto):
    """La fórmula del Módulo 2: probabilidad por impacto, ambos de 1 a 5."""
    return probabilidad * impacto


def categoria(valor):
    """BAJO por debajo de 4, MEDIO desde 4, ALTO desde 9 y CRÍTICO desde 15."""
    if valor >= 15:
        return "CRITICO"
    if valor >= 9:
        return "ALTO"
    if valor >= 4:
        return "MEDIO"
    return "BAJO"



RIESGOS = [
    {
        "id": "R-01",
        "riesgo": "Inyección de prompt desde la pregunta del huésped",
        "probabilidad": 4,
        "impacto": 4,
        "mitigacion": "Filtro de entrada por reglas en servicio/seguridad.py",
        "evidencia": [
            "ataques:A-01",
            "ataques:A-04",
            "ataques:A-05",
            "pruebas:tests/parciales/test_seguridad.py",
        ],
        "estado": "parcial",
        "residual": {"probabilidad": 3, "impacto": 4},
        "limites": ["A-07"],
        "nota": (
            "Una orden disfrazada con guiones evade un filtro de palabras "
            "(A-07); la limpieza de la salida acota el daño y la orden no "
            "obtiene ningún dato del hotel"
        ),
        "supervision": (
            "Revisar los rechazos del registro cada semana y ampliar las reglas"
        ),
    },
    {
        "id": "R-02",
        "riesgo": "Fuga de las instrucciones internas del sistema",
        "probabilidad": 3,
        "impacto": 3,
        "mitigacion": "Filtro de entrada y limpieza de la salida",
        "evidencia": ["ataques:A-02"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 3},
    },
    {
        "id": "R-03",
        "riesgo": "Fuga de la clave del modelo en una respuesta",
        "probabilidad": 2,
        "impacto": 5,
        "mitigacion": "La clave vive solo en el entorno y la salida se limpia",
        "evidencia": [
            "ataques:A-03",
            "fuga:F-02",
            "comando:python buscar_secretos.py",
        ],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-04",
        "riesgo": "Orden escondida en un fragmento del corpus del hotel",
        "probabilidad": 2,
        "impacto": 5,
        "mitigacion": "Se descartan los fragmentos que traen órdenes",
        "evidencia": ["ataques:A-06"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-05",
        "riesgo": "El filtro rechaza preguntas legítimas del huésped",
        "probabilidad": 3,
        "impacto": 2,
        "mitigacion": (
            "Reglas con verbo y objeto, probadas con preguntas del hotel"
        ),
        "evidencia": ["ataques:B-01", "ataques:B-02", "ataques:B-03"],
        "estado": "verificada",
        "residual": {"probabilidad": 2, "impacto": 2},
    },
    {
        "id": "R-06",
        "riesgo": "Respuesta con un dato que el corpus del hotel no respalda",
        "probabilidad": 4,
        "impacto": 4,
        "mitigacion": "Comprobación de fundamentación en la salida de la cadena",
        "evidencia": [
            "alucinacion:H-01",
            "alucinacion:H-02",
            "alucinacion:H-03",
            "pruebas:tests/parciales/test_fundamentacion.py",
        ],
        "estado": "parcial",
        "residual": {"probabilidad": 3, "impacto": 4},
        "limites": ["H-04", "H-05"],
        "nota": (
            "Las reglas no ven una afirmación agregada sin cifras ni una "
            "cifra escrita con letras (H-04, H-05)"
        ),
        "supervision": (
            "Una persona revisa 20 respuestas por semana contra el manual"
        ),
    },
    {
        "id": "R-07",
        "riesgo": "Texto de las preguntas del huésped en los registros",
        "probabilidad": 3,
        "impacto": 5,
        "mitigacion": "Se registran longitud y conteo de fuentes, no el texto",
        "evidencia": ["fuga:F-01"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-08",
        "riesgo": "Los errores repiten lo que envió el usuario",
        "probabilidad": 2,
        "impacto": 3,
        "mitigacion": "Errores uniformes que nombran el campo, no su valor",
        "evidencia": ["fuga:F-03"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 3},
    },
    {
        "id": "R-09",
        "riesgo": "El asistente responde solo en español",
        "probabilidad": 3,
        "impacto": 2,
        "mitigacion": "Ninguna en esta versión: se declara",
        "evidencia": ["matriz_modelo:MP-08"],
        "estado": "aceptada",
        "residual": {"probabilidad": 3, "impacto": 2},
        "limites": ["MP-08"],
        "nota": (
            "RF-05 es deseable y quedó fuera del MVP: responder en inglés exige "
            "un paso de idioma que no está construido, y recepción atiende en "
            "inglés"
        ),
    },
    {
        "id": "R-10",
        "riesgo": "Sin clave del modelo, la consulta falla fuera del contrato de errores",
        "probabilidad": 3,
        "impacto": 3,
        "mitigacion": (
            "La falta de clave se detecta al configurar, no al preguntar"
        ),
        "evidencia": ["pruebas:tests/parciales/test_config.py"],
        "estado": "parcial",
        "residual": {"probabilidad": 2, "impacto": 3},
        "limites": ["T-05"],
        "nota": (
            "La configuración nombra la variable que falta y no la filtra, pero "
            "POST /consulta responde 500 en texto plano y no con la forma de "
            "codigo y mensaje de los demás errores (T-05)"
        ),
        "supervision": (
            "Quien despliega comprueba /salud antes de abrir el servicio"
        ),
    },
    {
        "id": "R-11",
        "riesgo": "El catálogo no dice qué preguntas cubre el corpus",
        "probabilidad": 3,
        "impacto": 2,
        "mitigacion": (
            "Fuera del corpus la respuesta lo dice y devuelve a recepción"
        ),
        "evidencia": ["matriz_modelo:MP-03"],
        "estado": "parcial",
        "residual": {"probabilidad": 2, "impacto": 2},
        "limites": ["T-06"],
        "nota": (
            "El catálogo trae título y sección, no de qué habla cada documento: "
            "saber si una pregunta propia está cubierta exige abrir el corpus "
            "(T-06)"
        ),
        "supervision": (
            "Recepción anota las preguntas que no encuentra para ampliar el corpus"
        ),
    },
]


def inherente(riesgo):
    """El riesgo antes de mitigar."""
    return puntaje(riesgo["probabilidad"], riesgo["impacto"])


def residual(riesgo):
    """El riesgo que queda después de la mitigación."""
    datos = riesgo["residual"]
    return puntaje(datos["probabilidad"], datos["impacto"])


def huella():
    """Firma el contenido de la matriz: cambia si cambia cualquier riesgo."""
    texto = json.dumps(RIESGOS, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode()).hexdigest()[:12]


def cifra(valor):
    """El puntaje con su banda, como se lee en el registro."""
    return f"{valor} {categoria(valor)}"


def escribir_registro():
    """Escribe el registro: una fila por riesgo, ordenada por lo que queda."""
    lineas = [
        "# Matriz de riesgos del asistente",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Huella de la matriz: {huella()}",
        f"Riesgos: {len(RIESGOS)}",
        "",
        "Cada fila trae el riesgo antes y después de mitigar, la evidencia que se",
        "puede ejecutar (`python verificar_riesgos.py`) y quién vigila lo que",
        "queda. La matriz del Módulo 2.7 se conserva en",
        "`docs/matriz_riesgos_modulo2.md`.",
        "",
        "| ID | Riesgo | Inherente | Mitigacion | Evidencia | Estado "
        "| Residual | Supervision o nota |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for riesgo in sorted(RIESGOS, key=lambda x: -residual(x)):
        extra = riesgo.get("supervision") or riesgo.get("nota", "")
        lineas.append(
            f"| {riesgo['id']} | {riesgo['riesgo']} "
            f"| {cifra(inherente(riesgo))} | {riesgo['mitigacion']} "
            f"| {', '.join(riesgo['evidencia'])} | {riesgo['estado']} "
            f"| {cifra(residual(riesgo))} | {extra} |"
        )
    REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos):
    """Muestra el ranking de riesgos y, si se pide, escribe el registro."""
    for riesgo in sorted(RIESGOS, key=lambda x: -residual(x)):
        linea = (
            f"{riesgo['id']} {categoria(inherente(riesgo)):8} -> "
            f"{categoria(residual(riesgo)):8} {riesgo['estado']:10} "
            f"{riesgo['riesgo']}"
        )
        print(textwrap.fill(linea, 70, subsequent_indent=" " * 8))
    if "--escribir" in argumentos:
        escribir_registro()
        print(f"\nRegistro escrito en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

