"""Calcula el puntaje del Gate 3 con la evidencia del repositorio y escribe el informe.

No repite ninguna comprobación: ejecuta los verificadores que ya existen, lee
cuántas cumplieron y las agrupa por criterio con ``rubrica_gate3.py``. Eso es lo
que lo hace difícil de engañar: la evidencia es la de siempre, no un puntaje que
se pone uno mismo.

Uso, desde la raíz del repositorio:

    python verificar_gate3.py --modo sin-docker   # rápido: omite Docker y cuota
    python verificar_gate3.py --modo docker       # incluye lo que vive en contenedores
    python verificar_gate3.py --json              # la tabla, para otra herramienta

Escribe ``docs/gate3.md`` siempre; ``--json`` añade la salida legible por máquina.

El veredicto nunca es «APROBADO»: el §7.2 del ROADMAP deja el cuarto criterio no
compensable pendiente de confirmación oficial y la demo en vivo la confirma una
persona. Si todo cumple, el resultado es ``PROVISIONAL`` y el informe dice qué
falta para cerrarlo. Devuelve 0 solo si el puntaje llega al umbral y ningún no
compensable falla.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
import textwrap
from pathlib import Path

from rubrica_gate3 import (
    CRITERIOS,
    ENTREGABLES,
    NO_COMPENSABLES,
    UMBRAL,
    nota,
)

RAIZ = Path(__file__).resolve().parent
INFORME = RAIZ / "docs" / "gate3.md"
TOPE_DE_UNA_FUENTE = 600
PY = sys.executable

# Los parciales que miden la integración con el modelo, sin red ni cuota.
PARCIALES_IA = [
    f"tests/parciales/{nombre}.py"
    for nombre in (
        "test_cadena", "test_contratos", "test_fundamentacion",
        "test_modelo", "test_prompt", "test_recuperar", "test_respaldo",
        "test_seguridad",
    )
]

# fuente -> (orden, familia). "rapido" se ejecuta en los dos modos; "docker" y
# "cuota" solo con --modo docker, y cuando se omiten el criterio se puntúa con
# las fuentes que sí corrieron, nunca con una nota supuesta.
FUENTES = {
    "ficha": ([PY, "verificar_ficha_completa.py"], "rapido"),
    "decisiones": ([PY, "verificar_decisiones.py"], "rapido"),
    "frio": ([PY, "probar_en_frio.py"], "docker"),
    "demo": ([PY, "ensayo_demo.py"], "rapido"),
    "respaldo": ([PY, "ensayo_demo.py", "--comprobar"], "rapido"),
    "mitigaciones": ([PY, "verificar_mitigaciones.py"], "cuota"),
    "ia": ([PY, "-m", "pytest", "-q", *PARCIALES_IA], "rapido"),
    "servicio": ([PY, "verificar_servicio.py"], "rapido"),
    "api_md": ([PY, "generar_api_md.py", "--comprobar"], "rapido"),
    "dockerfile": ([PY, "verificar_dockerfile.py"], "rapido"),
    "compose": ([PY, "verificar_entrega.py"], "rapido"),
    "pytest": ([PY, "-m", "pytest", "-q"], "rapido"),
    "matriz": ([PY, "verificar_matriz.py"], "rapido"),
    "parciales": ([PY, "verificar_parciales.py"], "rapido"),
    "riesgos": ([PY, "verificar_riesgos.py"], "rapido"),
    "secretos": ([PY, "buscar_secretos.py"], "docker"),
    "registro": ([PY, "verificar_registro.py"], "rapido"),
    "readme": ([PY, "verificar_readme.py"], "rapido"),
    "transferencia": ([PY, "verificar_transferencia.py"], "rapido"),
    "guion": ([PY, "medir_guion.py"], "rapido"),
    "stack": ([PY, "verificar_stack.py"], "docker"),
    "ejecucion": ([PY, "verificar_ejecucion.py"], "docker"),
}

LIMITES_DEL_INFORME = [
    "Que la presentación se haya construido: solo se mide el guion.",
    "Que el tiempo de la demo sea el de una persona real: es una estimación con "
    "130 palabras por minuto.",
    "Que los criterios no compensables sean los definitivos: son una propuesta "
    "del equipo de diseño instruccional que el validador debe confirmar.",
    "Lo que solo confirma el evaluador (ver la sección anterior).",
    "Lo que viva en los contenedores, si el modo fue sin Docker.",
]

CUMPLIDAS = re.compile(r"(\d+) de (\d+) (?:comprobaciones|reglas|pasos)")



def cifras_de_pytest(salida: str) -> tuple[int, int]:
    """(pasan, total) de la línea de resumen de pytest.

    Los omitidos quedan fuera del total: son pruebas que no se pudieron correr
    sin clave, no pruebas que fallaron. Contarlos como no cumplidas bajaría el
    criterio por una condición del entorno.
    """
    cuentas = {}
    for clave in ("passed", "failed", "error"):
        cuentas[clave] = sum(
            int(numero) for numero in re.findall(rf"(\d+) {clave}", salida)
        )
    return cuentas["passed"], sum(cuentas.values())


def leer_cifras(salida: str, codigo: int, es_pytest: bool = False) -> tuple[int, int]:
    """Convierte lo que imprime un verificador en (cumplidas, total)."""
    if es_pytest:
        cumplidas, total = cifras_de_pytest(salida)
        if total:
            return cumplidas, total
    vistas = CUMPLIDAS.findall(salida)
    if vistas:
        cumplidas, total = map(int, vistas[-1])
        if codigo != 0 and cumplidas == total:
            total += 1  # falló algo después de contar
        return cumplidas, total
    return (1, 1) if codigo == 0 else (0, 1)


def primera_causa(salida: str, codigo: int) -> str:
    """La primera línea que explica un fallo, sin sangrías."""
    lineas = salida.splitlines()
    for indice, linea in enumerate(lineas):
        if linea.startswith(("FALLA", "FAILED")):
            causa = [linea.split(" ", 1)[1].strip()]
            for siguiente in lineas[indice + 1:]:
                if not siguiente.startswith("      "):
                    break
                causa.append(siguiente.strip())
            return " ".join(causa)
    utiles = [linea.strip() for linea in lineas if linea.strip()]
    return utiles[-1] if codigo != 0 and utiles else ""


def correr_fuente(nombre: str) -> tuple[int, int, str]:
    """(cumplidas, total, causa del primer fallo o cadena vacía)."""
    orden, _familia = FUENTES[nombre]
    try:
        proceso = subprocess.run(
            orden,
            cwd=RAIZ,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env={**os.environ, "PYTHONUTF8": "1"},
            timeout=TOPE_DE_UNA_FUENTE,
        )
    except subprocess.TimeoutExpired:
        return 0, 1, f"tardó más de {TOPE_DE_UNA_FUENTE} s"
    salida = (proceso.stdout or "") + (proceso.stderr or "")
    cumplidas, total = leer_cifras(salida, proceso.returncode, "pytest" in orden)
    causa = primera_causa(salida, proceso.returncode)
    return cumplidas, total, causa if cumplidas != total else ""


def puntuar(resultados: dict) -> list[tuple[dict, float, str]]:
    """[(criterio, puntos, evidencia)] con la media simple por fuente."""
    filas = []
    for criterio in CRITERIOS:
        usadas = [fuente for fuente in criterio["fuentes"] if fuente in resultados]
        if not usadas:
            filas.append((criterio, 0.0, "sin evidencia"))
            continue
        fracciones = [
            resultados[fuente][0] / resultados[fuente][1] for fuente in usadas
        ]
        puntos = criterio["peso"] * sum(fracciones) / len(fracciones)
        evidencia = ", ".join(
            f"{fuente} {resultados[fuente][0]}/{resultados[fuente][1]}"
            for fuente in usadas
        )
        filas.append((criterio, puntos, evidencia))
    return filas


def estados_no_compensables(resultados: dict, omitidas: list[str] | None = None) -> dict:
    """Estado de cada no compensable, distinguiendo «falla» de «sin comprobar».

    Una fuente omitida por el modo no es una fuente rota: sin Docker no se puede
    decir que NC-1 falle, se dice que se cumple con la evidencia disponible y
    qué falta. Lo que sí falla es una fuente que corrió y no cumplió.
    """
    omitidas = omitidas or []
    estados = {}
    for bloqueado in NO_COMPENSABLES:
        if not bloqueado["fuentes"]:
            estados[bloqueado["id"]] = "lo confirma el evaluador"
            continue
        usadas = [f for f in bloqueado["fuentes"] if f in resultados]
        sin_correr = [f for f in bloqueado["fuentes"] if f in omitidas]
        if not usadas:
            estados[bloqueado["id"]] = "sin comprobar en este modo: " + ", ".join(sin_correr)
            continue
        rotas = [f for f in usadas if resultados[f][0] != resultados[f][1]]
        if rotas:
            estados[bloqueado["id"]] = "falla " + ", ".join(rotas)
        elif sin_correr:
            estados[bloqueado["id"]] = "cumple con evidencia parcial (faltan " +                 ", ".join(sin_correr) + ")"
        else:
            estados[bloqueado["id"]] = "cumple"
    return estados


def no_compensables_que_fallan(resultados: dict, omitidas: list[str] | None = None):
    """Los no compensables cuya evidencia corrió y falló."""
    estados = estados_no_compensables(resultados, omitidas)
    return [
        (bloqueado, estados[bloqueado["id"]])
        for bloqueado in NO_COMPENSABLES
        if estados[bloqueado["id"]].startswith("falla")
    ]


def decidir(puntaje: float, fallan: list, omitidas: list[str],
            faltan: list | None = None) -> tuple[str, str]:
    """Orden de la decisión: entregables, no compensables, umbral y provisional."""
    if faltan:
        nombres = ", ".join(nombre for nombre, _archivos in faltan)
        return "NO CUMPLE", f"faltan entregables: {nombres}"
    if fallan:
        return "NO CUMPLE", "un criterio no compensable falla"
    if puntaje < UMBRAL:
        return "NO CUMPLE", f"el puntaje no llega a {UMBRAL}"
    if omitidas:
        return "PROVISIONAL", "faltan las comprobaciones con Docker: " + ", ".join(omitidas)
    return "PROVISIONAL", "queda la confirmación del evaluador sobre NC-3 y NC-4"


def confirma_el_evaluador() -> list[tuple[str, str]]:
    """[(id, qué confirma)] de lo que ningún programa puede comprobar."""
    return [
        (bloqueado["id"], bloqueado["evaluador"])
        for bloqueado in NO_COMPENSABLES
        if "evaluador" in bloqueado
    ]


def entregables_que_faltan() -> list[tuple[str, list[str]]]:
    """Los entregables con archivos ausentes, con la lista de los que faltan."""
    faltan = []
    for nombre, archivos in ENTREGABLES:
        ausentes = [archivo for archivo in archivos if not (RAIZ / archivo).is_file()]
        if ausentes:
            faltan.append((nombre, ausentes))
    return faltan



def huella(resultados: dict) -> str:
    """Hash corto de la evidencia: dos corridas iguales dan la misma huella."""
    texto = json.dumps(resultados, sort_keys=True)
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:12]


def informe(modo: str, resultados: dict, filas: list, puntaje: float,
            fallan: list, veredicto: tuple[str, str],
            faltan: list | None = None, omitidas: list[str] | None = None) -> str:
    """Arma las cinco secciones del informe, sin firmar lo que no puede firmar."""
    estados = estados_no_compensables(resultados, omitidas)
    lineas = [
        "# Informe del Gate 3",
        "",
        f"Fecha: {datetime.date.today().isoformat()}",
        f"Modo: {modo}",
        f"Huella de la evidencia: {huella(resultados)}",
        f"Puntaje: {puntaje:.1f} de 100 (umbral {UMBRAL})",
        f"Nota: {nota(puntaje):.1f} (escala 1 a 7; {UMBRAL} puntos dan 4.0)",
        f"Resultado: {veredicto[0]}",
        "",
        f"Motivo: {veredicto[1]}.",
        "",
        "## Criterios",
        "",
        "| ID | Criterio | Peso | Puntos | Evidencia |",
        "|----|----------|------|--------|-----------|",
    ]
    for criterio, puntos, evidencia in filas:
        lineas.append(
            f"| {criterio['id']} | {criterio['nombre']} | {criterio['peso']} | "
            f"{puntos:.1f} | {evidencia} |"
        )
    lineas += [
        "",
        "## No compensables",
        "",
        "| ID | Criterio | Estado |",
        "|----|----------|--------|",
    ]
    for bloqueado in NO_COMPENSABLES:
        lineas.append(
            f"| {bloqueado['id']} | {bloqueado['nombre']} | {estados[bloqueado['id']]} |"
        )
    lineas += [
        "",
        "## Lo que confirma el evaluador",
        "",
        "| ID | Qué confirma |",
        "|----|--------------|",
    ]
    for identificador, que in confirma_el_evaluador():
        lineas.append(f"| {identificador} | {que} |")
    lineas += [
        "",
        "## Entregables",
        "",
        "| Entregable | Archivos | Estado |",
        "|------------|----------|--------|",
    ]
    ausentes = {archivo for _nombre, lista in (faltan or []) for archivo in lista}
    for nombre, archivos in ENTREGABLES:
        faltantes = [archivo for archivo in archivos if archivo in ausentes]
        estado = f"falta: {', '.join(faltantes)}" if faltantes else "completo"
        lineas.append(f"| {nombre} | {', '.join(archivos)} | {estado} |")
    lineas += ["", "## Lo que este informe no demuestra", ""]
    lineas += [f"- {limite}" for limite in LIMITES_DEL_INFORME]
    return "\n".join(lineas) + "\n"


def imprimir(marca: str, nombre: str, detalle: str, salida=sys.stdout) -> None:
    """Imprime una línea de resultado, ajustada a 70 columnas."""
    print(textwrap.fill(f"{marca} {nombre} {detalle}", 70,
                        subsequent_indent="      "), file=salida)


def bajar() -> None:
    """Apaga la composición, sin importar si estaba arriba."""
    subprocess.run(
        ["docker", "compose", "down"], cwd=RAIZ, capture_output=True,
        text=True, encoding="utf-8", errors="replace",
    )


def levantar() -> str:
    """Vuelve a levantar la solución; devuelve la causa si no pudo."""
    proceso = subprocess.run(
        ["docker", "compose", "up", "-d", "--build", "--wait",
         "--wait-timeout", "180"],
        cwd=RAIZ, capture_output=True, text=True, encoding="utf-8",
        errors="replace",
    )
    if proceso.returncode == 0:
        return ""
    lineas = [linea for linea in (proceso.stdout or "").splitlines() if linea.strip()]
    return lineas[-1][:150] if lineas else "sin mensaje"



def correr_todas(con_docker: bool, salida=sys.stdout) -> tuple[dict, list[str]]:
    """Ejecuta las fuentes del modo y devuelve resultados y las omitidas."""
    resultados, omitidas = {}, []
    if con_docker:
        bajar()
    try:
        for nombre, (_orden, familia) in FUENTES.items():
            if familia != "rapido" and not con_docker:
                omitidas.append(nombre)
                imprimir("OMITE", nombre, f"-> requiere {familia}", salida)
                continue
            cumplidas, total, causa = correr_fuente(nombre)
            resultados[nombre] = (cumplidas, total)
            marca = "PASA " if cumplidas == total else "FALLA"
            detalle = f"-> {cumplidas} de {total}"
            if causa:
                detalle += f": {causa}"
            imprimir(marca, nombre, detalle, salida)
            # "frio" necesita el puerto libre y deja todo apagado; "stack" apaga
            # lo que levanta. Las demás fuentes del modo docker lo necesitan vivo.
            if con_docker and nombre in ("frio", "stack"):
                causa_al_levantar = levantar()
                if causa_al_levantar:
                    imprimir("FALLA", "levantar", "-> " + causa_al_levantar, salida)
    finally:
        if con_docker:
            bajar()
    return resultados, omitidas


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(errors="replace")
    analizador = argparse.ArgumentParser(
        description="Calcula el puntaje del Gate 3 con la evidencia del repositorio."
    )
    analizador.add_argument("--modo", choices=("sin-docker", "docker"),
                            default="sin-docker",
                            help="docker incluye los contenedores y la cuota")
    analizador.add_argument("--json", action="store_true",
                            help="imprime el resultado legible por máquina")
    opciones = analizador.parse_args(argv)
    salida = sys.stderr if opciones.json else sys.stdout

    faltan = entregables_que_faltan()
    for nombre, ausentes in faltan:
        imprimir("FALTA", nombre, "-> " + ", ".join(ausentes), salida)
    if faltan:
        print(f"\n{len(faltan)} de {len(ENTREGABLES)} entregables incompletos: "
              "el informe los anota y el resultado no puede cumplir", file=salida)

    resultados, omitidas = correr_todas(opciones.modo == "docker", salida)
    filas = puntuar(resultados)
    puntaje = sum(puntos for _criterio, puntos, _evidencia in filas)
    fallan = no_compensables_que_fallan(resultados, omitidas)
    veredicto = decidir(puntaje, fallan, omitidas, faltan)

    INFORME.parent.mkdir(parents=True, exist_ok=True)
    INFORME.write_text(
        informe(opciones.modo, resultados, filas, puntaje, fallan, veredicto,
                faltan, omitidas),
        encoding="utf-8",
    )

    estados = estados_no_compensables(resultados, omitidas)
    if opciones.json:
        print(json.dumps({
            "modo": opciones.modo,
            "fecha": datetime.date.today().isoformat(),
            "huella": huella(resultados),
            "puntaje": round(puntaje, 1),
            "umbral": UMBRAL,
            "nota": round(nota(puntaje), 1),
            "resultado": veredicto[0],
            "motivo": veredicto[1],
            "criterios": [
                {"id": criterio["id"], "peso": criterio["peso"],
                 "puntos": round(puntos, 1), "evidencia": evidencia}
                for criterio, puntos, evidencia in filas
            ],
            "no_compensables": [
                {"id": bloqueado["id"], "estado": estados[bloqueado["id"]]}
                for bloqueado in NO_COMPENSABLES
            ],
            "omitidas": omitidas,
            "informe": str(INFORME.relative_to(RAIZ)),
        }, ensure_ascii=False, indent=2))
        return 0 if puntaje >= UMBRAL and not fallan and not faltan else 1

    print()
    print(f"Puntaje: {puntaje:.1f} de 100 (umbral {UMBRAL}); nota {nota(puntaje):.1f}")
    print(f"Resultado: {veredicto[0]} — {veredicto[1]}")
    print(f"Informe escrito en {INFORME.relative_to(RAIZ)}")
    return 0 if puntaje >= UMBRAL and not fallan and not faltan else 1


if __name__ == "__main__":
    sys.exit(main())
