"""Ejecuta los escenarios de extremo a extremo de la solución del hotel.

Recorre el camino real: los contenedores, la red entre ellos, el contrato HTTP y
la cadena completa. Usa la interfaz como lo haría una persona y deja la API
directa solo para diagnosticar.

Uso, desde la raíz del repositorio y con la composición levantada:
    python ejecutar_escenarios.py [--destino interfaz|api] [--dos-veces]

Código de salida 0 solo si todos los escenarios se cumplen (y, con
``--dos-veces``, si la segunda corrida da los mismos estados y motivos).
"""

import sys
import time

import httpx2

from escenarios import ESCENARIOS

DESTINOS = {
    "interfaz": "http://127.0.0.1:8080",
    "api": "http://127.0.0.1:8000",
}


def enviar(base, pregunta, destino):
    """Hace la petición por el camino que corresponda al destino.

    El método no se elige a gusto: se respeta el contrato de cada punto de
    entrada. La interfaz recibe la pregunta en la dirección y pedir algo sin
    modificar nada es un GET; la API la recibe en el cuerpo JSON de un POST.
    """
    if destino == "interfaz":
        return httpx2.get(
            base + "/preguntar",
            params={"texto": pregunta},
            timeout=30,
        )
    return httpx2.post(
        base + "/consulta", json={"pregunta": pregunta}, timeout=30
    )


def evaluar(escenario, respuesta):
    """Devuelve los motivos por los que no se cumple (lista vacía: pasa)."""
    motivos = []
    if respuesta.status_code != escenario["estado"]:
        motivos.append(
            f"estado {respuesta.status_code}, "
            f"se esperaba {escenario['estado']}"
        )

    texto = respuesta.text
    for esperado in escenario["contiene"]:
        if esperado not in texto:
            motivos.append(f"falta {esperado!r}")
    for prohibido in escenario.get("no_contiene", []):
        if prohibido in texto:
            motivos.append(f"no debia aparecer {prohibido!r}")

    if "fuentes" in escenario:
        try:
            fuentes = respuesta.json().get("fuentes")
        except ValueError:
            fuentes = None
        if fuentes != escenario["fuentes"]:
            motivos.append(
                f"fuentes {fuentes}, se esperaba {escenario['fuentes']}"
            )
    return motivos


def correr(destino="interfaz"):
    """Ejecuta todos los escenarios; devuelve un resultado por cada uno.

    Si la solución no responde, no se cae: registra el motivo y sigue, para que
    un solo fallo no oculte los demás.
    """
    base = DESTINOS[destino]
    resultados = []

    for escenario in ESCENARIOS:
        inicio = time.perf_counter()
        try:
            respuesta = enviar(base, escenario["pregunta"], destino)
            motivos = evaluar(escenario, respuesta)
            estado, cuerpo = respuesta.status_code, respuesta.text
        except httpx2.HTTPError as error:
            motivos = [f"sin respuesta: {type(error).__name__}"]
            estado, cuerpo = 0, ""

        milisegundos = round((time.perf_counter() - inicio) * 1000)
        resultados.append(
            {
                "id": escenario["id"],
                "categoria": escenario["categoria"],
                "estado": estado,
                "ms": milisegundos,
                "motivos": motivos,
                "cuerpo": cuerpo,
                "descripcion": escenario["descripcion"],
            }
        )
    return resultados


def imprimir(resultados):
    """Muestra una línea por escenario y el resumen; True si pasan todos."""
    for resultado in resultados:
        marca = "PASA " if not resultado["motivos"] else "FALLA"
        print(
            f"{marca} {resultado['id']} {resultado['categoria']:<16} "
            f"{resultado['estado']:>3} {resultado['ms']:>4} ms  "
            f"{resultado['descripcion']}"
        )
        for motivo in resultado["motivos"]:
            print(f"      -> {motivo}")

    cumplidos = sum(1 for resultado in resultados if not resultado["motivos"])
    print(f"\n{cumplidos} de {len(resultados)} escenarios cumplidos")
    return cumplidos == len(resultados)


def firma(resultados):
    """Lo que debe repetirse igual en dos corridas: estado y motivos.

    Los milisegundos no entran: varían en cada corrida y compararlos diría que
    dos ejecuciones idénticas son distintas.
    """
    return [
        (resultado["id"], resultado["estado"], tuple(resultado["motivos"]))
        for resultado in resultados
    ]


def main(argumentos):
    destino = "interfaz"
    if "--destino" in argumentos:
        destino = argumentos[argumentos.index("--destino") + 1]
    if destino not in DESTINOS:
        print(f"destino desconocido: {destino}")
        return 2

    primera = correr(destino)
    todo_bien = imprimir(primera)

    if "--dos-veces" in argumentos:
        igual = firma(primera) == firma(correr(destino))
        print(
            "Segunda corrida: "
            + ("mismos resultados" if igual else "RESULTADOS DISTINTOS")
        )
        todo_bien = todo_bien and igual

    return 0 if todo_bien else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

