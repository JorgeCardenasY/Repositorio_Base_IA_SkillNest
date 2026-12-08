"""Verifica la composición completa del Hotel Amaru (U3.3-05).

Levanta la composición, comprueba siete cosas y la apaga al terminar, incluso
si algo falla:

- STK-1 la composición es válida (``docker compose config``);
- STK-2 levanta y deja los dos servicios en marcha;
- STK-3 los dos servicios están sanos, no solo arrancados;
- STK-4 la API responde y su contrato se mantiene;
- STK-5 la interfaz alcanza la API por la red interna de Compose;
- STK-6 la tabla de casos de ``casos.py`` pasa contra la API de la composición;
- STK-7 ``docker compose down`` deja todo apagado.

Las dos direcciones de abajo son las del ``compose.yaml``: si publicas otros
puertos, cámbialas aquí y en el README.

Uso:
    python verificar_stack.py
"""

import json
import subprocess
import sys
import time

import httpx2

from casos import CASOS, ejecutar_caso

BASE_API = "http://127.0.0.1:8000"
BASE_INTERFAZ = "http://127.0.0.1:8080"


def compose(*args):
    """Ejecuta un comando de docker compose y devuelve (codigo, salida)."""
    r = subprocess.run(["docker", "compose", *args], capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def estado_servicios():
    """Devuelve {servicio: estado} según ``docker compose ps``."""
    codigo, salida = compose("ps", "--format", "json")
    if codigo != 0 or not salida:
        return {}
    estados = {}
    for linea in salida.splitlines():
        linea = linea.strip()
        if not linea:
            continue
        try:
            datos = json.loads(linea)
        except json.JSONDecodeError:
            continue
        estados[datos.get("Service", "?")] = datos.get("Health") or datos.get("State", "")
    return estados


def esperar_sanos(segundos=120):
    """Espera a que todos los servicios estén sanos; devuelve el último estado."""
    limite = time.time() + segundos
    estados = {}
    while time.time() < limite:
        estados = estado_servicios()
        if estados and all(estado == "healthy" for estado in estados.values()):
            return estados
        time.sleep(2)
    return estados


def configuracion_valida():
    """STK-1: ``docker compose config`` lee el archivo sin errores."""
    codigo, salida = compose("config", "--quiet")
    if codigo != 0:
        return False, salida.splitlines()[0] if salida else "compose config fallo"
    return True, "compose.yaml es valido"


def levanta():
    """STK-2: la composición construye y arranca sus servicios."""
    codigo, salida = compose("up", "-d", "--build")
    if codigo != 0:
        ultimas = " | ".join(salida.splitlines()[-3:])
        return False, f"docker compose up fallo: {ultimas}"
    estados = estado_servicios()
    if len(estados) < 2:
        return False, f"solo {len(estados)} servicio(s) en marcha: {sorted(estados)}"
    return True, f"en marcha: {sorted(estados)}"


def sanos():
    """STK-3: todos los servicios quedan en healthy, no solo en running."""
    estados = esperar_sanos()
    if not estados:
        return False, "docker compose ps no devolvio servicios"
    enfermos = [nombre for nombre, estado in estados.items() if estado != "healthy"]
    if enfermos:
        return False, f"sin healthy: {enfermos} ({estados})"
    return True, f"healthy: {sorted(estados)}"


def api_responde():
    """STK-4: la API publicada responde el contrato del servicio."""
    with httpx2.Client(base_url=BASE_API, timeout=30) as cliente:
        salud = cliente.get("/salud")
        documentos = cliente.get("/documentos")
    if salud.status_code != 200 or salud.json().get("estado") != "ok":
        return False, f"GET /salud respondio {salud.status_code}"
    if documentos.status_code != 200 or len(documentos.json()) != 10:
        return False, "GET /documentos no devolvio los 10 documentos"
    entorno = salud.json().get("entorno", "?")
    return True, f"/salud ok (entorno {entorno}) y 10 documentos"


def interfaz_alcanza_api():
    """STK-5: la interfaz llega a la API por el nombre del servicio."""
    try:
        respuesta = httpx2.get(f"{BASE_INTERFAZ}/salud", timeout=15)
    except httpx2.HTTPError as error:
        return False, f"la interfaz no responde: {error!r}"
    if respuesta.status_code != 200:
        return False, f"GET /salud de la interfaz respondio {respuesta.status_code}"
    datos = respuesta.json()
    if not datos.get("alcanzable"):
        return False, f"la interfaz no alcanza {datos.get('api')}"
    return True, f"la interfaz alcanza {datos.get('api')}"


def casos_pasan():
    """STK-6: la tabla de casos del hotel pasa contra la API de la composición."""
    with httpx2.Client(base_url=BASE_API, timeout=60) as cliente:
        resultados = [ejecutar_caso(cliente, caso) for caso in CASOS]
    fallidos = [caso["id"] for caso, (ok, _, _) in zip(CASOS, resultados) if not ok]
    if fallidos:
        return False, f"casos fallidos: {fallidos}"
    return True, f"{len(CASOS)} de {len(CASOS)} casos"


def apagado_limpio():
    """STK-7: ``docker compose down`` no deja contenedores de la composición."""
    codigo, salida = compose("down")
    if codigo != 0:
        return False, f"docker compose down fallo: {salida.splitlines()[-1]}"
    codigo, restantes = compose("ps", "-q")
    if restantes:
        return False, f"quedan contenedores: {restantes.split()}"
    return True, "sin contenedores despues de down"


COMPROBACIONES = [
    ("STK-1", "composicion valida", configuracion_valida),
    ("STK-2", "levanta los servicios", levanta),
    ("STK-3", "servicios sanos", sanos),
    ("STK-4", "la API responde", api_responde),
    ("STK-5", "la interfaz alcanza la API", interfaz_alcanza_api),
    ("STK-6", "la tabla de casos pasa", casos_pasan),
    ("STK-7", "se apaga sin dejar restos", apagado_limpio),
]


def ejecutar():
    """Recorre las comprobaciones y apaga la composición al salir, pase lo que pase."""
    cumplidas = 0
    try:
        for id_, descripcion, prueba in COMPROBACIONES:
            try:
                ok, evidencia = prueba()
            except Exception as error:  # noqa: BLE001 - se informa, no se propaga
                ok, evidencia = False, f"error: {error!r}"
            estado = "PASA " if ok else "FALLA"
            print(f"{estado} {id_} {descripcion} -> {evidencia}")
            cumplidas += 1 if ok else 0
            if id_ == "STK-1" and not ok:
                # Sin composición válida no hay nada que levantar.
                break
    finally:
        compose("down")
    total = len(COMPROBACIONES)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return cumplidas == total


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
