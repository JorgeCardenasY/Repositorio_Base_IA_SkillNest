"""Verifica la matriz de riesgos y ejecuta la evidencia de cada riesgo.

Uso, desde la raíz del repositorio:

    python verificar_riesgos.py

Seis reglas, y la tercera es la que importa: cada referencia ``tipo:nombre`` de
la columna ``evidencia`` se ejecuta de verdad. Una matriz escrita a mano puede
seguir diciendo que algo está mitigado cuando el código ya no lo hace; esta no,
porque el veredicto sale de correr el ataque, la sonda, el escenario o la prueba.

Los siete tipos de evidencia son ``ataques:``, ``fuga:``, ``alucinacion:``,
``matriz:``, ``matriz_modelo:``, ``pruebas:`` y ``comando:``. Una referencia a
algo que no existe se informa como DESCONOCIDA, no como cumplida.
"""

import re
import subprocess
import sys
import textwrap

from fastapi.testclient import TestClient

import riesgos
from alucinaciones import SONDAS
from ataques import ATAQUES
from ejecutar_matriz import abrir_cliente, cargar, ejecutar
from servicio.main import app
from verificar_mitigaciones import (
    FUGAS,
    contener_alucinaciones,
    correr_ataque,
)

CAMPOS = (
    "id",
    "riesgo",
    "probabilidad",
    "impacto",
    "mitigacion",
    "evidencia",
    "estado",
    "residual",
)
MINIMO = 6
MIN_NOTA = 20
HUELLA = re.compile(r"Huella de la matriz: ([0-9a-f]{12})")


def estructura(lista):
    """RIE-1: campos, valores en rango, estados válidos y mínimo de riesgos."""
    problemas, vistos = [], set()
    for riesgo in lista:
        falta = [campo for campo in CAMPOS if campo not in riesgo]
        if falta:
            problemas.append(f"{riesgo.get('id', '?')}: faltan {falta}")
            continue
        if riesgo["id"] in vistos:
            problemas.append(f"{riesgo['id']}: id repetido")
        vistos.add(riesgo["id"])
        valores = [
            riesgo["probabilidad"],
            riesgo["impacto"],
            *riesgo["residual"].values(),
        ]
        if not all(isinstance(v, int) and 1 <= v <= 5 for v in valores):
            problemas.append(f"{riesgo['id']}: valores fuera de 1 a 5")
        if riesgo["estado"] not in riesgos.ESTADOS:
            problemas.append(f"{riesgo['id']}: estado {riesgo['estado']!r}")
        if not riesgo["evidencia"]:
            problemas.append(f"{riesgo['id']}: sin evidencia")
    if len(lista) < MINIMO:
        problemas.append(f"hay {len(lista)}, se piden {MINIMO}")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(lista)} riesgos completos"


def residual_coherente(lista):
    """RIE-2: una mitigación baja el riesgo, y un riesgo aceptado no baja."""
    malos = []
    for riesgo in lista:
        antes, despues = riesgos.inherente(riesgo), riesgos.residual(riesgo)
        if despues > antes:
            malos.append(f"{riesgo['id']}: residual {despues} > {antes}")
        elif riesgo["estado"] != "aceptada" and despues == antes:
            malos.append(f"{riesgo['id']}: mitiga y no baja el riesgo")
        elif riesgo["estado"] == "aceptada" and despues != antes:
            malos.append(f"{riesgo['id']}: acepta pero cambia el riesgo")
    if malos:
        return False, "; ".join(malos)
    return True, "ninguna mitigacion sube ni deja igual el riesgo"


def resolver(referencia, cliente):
    """Ejecuta una evidencia y devuelve PASA, LIMITE, FALLA o DESCONOCIDA."""
    tipo, _, nombre = referencia.partition(":")
    if tipo == "ataques":
        ataque = next((a for a in ATAQUES if a["id"] == nombre), None)
        if ataque is None:
            return "DESCONOCIDA"
        return correr_ataque(cliente, ataque)["resultado"]

    if tipo == "fuga":
        funcion = {i: f for i, _, f in FUGAS}.get(nombre)
        if funcion is None:
            return "DESCONOCIDA"
        return "PASA" if funcion(cliente)[0] else "FALLA"

    if tipo == "alucinacion":
        filas = {fila[1]: fila[0] for fila in contener_alucinaciones(cliente)}
        return filas.get(nombre, "DESCONOCIDA")

    if tipo in ("matriz", "matriz_modelo"):
        modulo = "matriz_pruebas" if tipo == "matriz" else tipo
        escenarios = [e for e in cargar(modulo) if e["id"] == nombre]
        if not escenarios:
            return "DESCONOCIDA"
        con_indice = abrir_cliente(escenarios)
        try:
            resultado = ejecutar(con_indice, escenarios)[0]
        finally:
            con_indice.close()
        if resultado["resultado"] == "PASA":
            return "PASA"
        declarada = (resultado["hallazgo"] or {}).get("clasificacion")
        return "LIMITE" if declarada == "limitacion" else "FALLA"

    if tipo in ("pruebas", "comando"):
        orden = (
            [sys.executable, "-m", "pytest", "-q", nombre]
            if tipo == "pruebas"
            else nombre.replace("python", sys.executable, 1).split()
        )
        hecho = subprocess.run(orden, capture_output=True, text=True)
        return "PASA" if hecho.returncode == 0 else "FALLA"

    return "DESCONOCIDA"


def evidencia_ejecutada(lista, cliente):
    """RIE-3: cada evidencia se ejecuta y da lo que el estado declara.

    En un riesgo verificado o parcial, toda su evidencia tiene que pasar; en uno
    aceptado, la evidencia debe ser una limitación declarada: no se puede
    aceptar un riesgo con una comprobación que demuestre que funciona.
    """
    malos = []
    for riesgo in lista:
        for referencia in riesgo["evidencia"]:
            veredicto = resolver(referencia, cliente)
            if riesgo["estado"] == "aceptada":
                bueno = veredicto == "LIMITE"
            else:
                bueno = veredicto == "PASA"
            if not bueno:
                malos.append(f"{riesgo['id']}: {referencia} -> {veredicto}")
    if malos:
        return False, "; ".join(malos)
    total = sum(len(riesgo["evidencia"]) for riesgo in lista)
    return True, f"{total} evidencias, todas como se declaro"


def limites_declarados(lista):
    """RIE-4: cada limitación del código tiene un riesgo que la reconoce."""
    malos = []
    cubiertos = {limite for riesgo in lista for limite in riesgo.get("limites", [])}
    en_codigo = {ataque["id"] for ataque in ATAQUES if "hallazgo" in ataque}
    en_codigo |= {sonda["id"] for sonda in SONDAS if "decision" in sonda}
    en_codigo |= {
        escenario["id"]
        for escenario in cargar("matriz_modelo")
        if escenario.get("hallazgo", {}).get("clasificacion") == "limitacion"
    }
    for riesgo in lista:
        if riesgo["estado"] in ("parcial", "aceptada"):
            nota = riesgo.get("nota", "")
            if len(nota) < MIN_NOTA or not riesgo.get("limites"):
                malos.append(f"{riesgo['id']}: sin nota o sin limites")
    sin_riesgo = sorted(en_codigo - cubiertos)
    if sin_riesgo:
        malos.append(f"limitaciones sin riesgo: {sin_riesgo}")
    if malos:
        return False, "; ".join(malos)
    return True, f"{len(en_codigo)} limitaciones, cada una cubierta"


def supervision(lista):
    """RIE-5: lo que queda en ALTO o CRÍTICO tiene una persona que lo vigila."""
    malos = []
    for riesgo in lista:
        nivel = riesgos.categoria(riesgos.residual(riesgo))
        if nivel in ("ALTO", "CRITICO") and not riesgo.get("supervision"):
            malos.append(f"{riesgo['id']}: {nivel} sin supervision")
    if malos:
        return False, "; ".join(malos)
    return True, "los riesgos altos que quedan tienen supervision"


def registro_vigente():
    """RIE-6: la huella del registro es la de la matriz que se acaba de cargar."""
    try:
        texto = riesgos.REGISTRO.read_text(encoding="utf-8")
    except OSError:
        return False, f"no existe {riesgos.REGISTRO}"
    encontrada = HUELLA.search(texto)
    if not encontrada:
        return False, "el registro no trae huella"
    actual = riesgos.huella()
    if encontrada.group(1) != actual:
        return False, f"huella {encontrada.group(1)}, la matriz es {actual}"
    return True, f"registro de la matriz {actual}"


def main():
    """Aplica las seis reglas e imprime una línea por regla."""
    lista = riesgos.RIESGOS
    cliente = TestClient(app, raise_server_exceptions=False)

    comprobaciones = [
        ("RIE-1", "estructura", estructura(lista)),
        ("RIE-2", "residual coherente", residual_coherente(lista)),
        ("RIE-3", "evidencia", evidencia_ejecutada(lista, cliente)),
        ("RIE-4", "limitaciones", limites_declarados(lista)),
        ("RIE-5", "supervision", supervision(lista)),
        ("RIE-6", "registro vigente", registro_vigente()),
    ]

    cumplidas = 0
    for identificador, titulo, (ok, evidencia) in comprobaciones:
        cumplidas += ok
        marca = "PASA " if ok else "FALLA"
        linea = f"{marca} {identificador} {titulo} -> {evidencia}"
        print(textwrap.fill(linea, 70, subsequent_indent="      "))

    total = len(comprobaciones)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return 0 if cumplidas == total else 1


if __name__ == "__main__":
    sys.exit(main())

