"""Punto de supervisión humana antes de activar un prompt (U2.7-06, Bloque 32).

Versionar el prompt permite auditar después; este módulo resuelve el problema
distinto de antes: activar una versión nueva en producción es una acción de
alto riesgo que no debería dispararse sola. El grafo propone la huella de la
versión candidata, la deja en un ``interrupt()`` y no ejecuta el nodo que la
activa hasta que una persona responde con ``Command(resume=True/False)``.

Dos detalles que la práctica suele omitir y aquí están cubiertos:

- cada solicitud usa un ``thread_id`` propio, porque reutilizar uno resuelto
  hace que el grafo no vuelva a pasar por la aprobación;
- ``resolver`` comprueba antes de reanudar que el hilo tiene algo pendiente y
  que la decisión es un booleano: ``Command(resume="no")`` activaría la versión,
  porque un texto no vacío es verdadero en Python.

El checkpointer durable (SQLite) es opcional: ``construir_grafo`` usa memoria
por defecto y ``abrir_checkpointer_durable`` permite que la aprobación sobreviva
a un reinicio del proceso.

Uso:
    python src/grafo_supervision.py
"""

import json
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

MOTIVO = "aprobar nueva version de prompt en produccion"

RUTA_REGISTRO = Path(__file__).resolve().parents[1] / "docs" / "registro_supervision.jsonl"


class EstadoDespliegue(TypedDict):
    huella_nueva: str
    aprobado: bool


def proponer(estado: EstadoDespliegue):
    #Nodo de entrada: la huella ya viene en el estado; aquí solo se anuncia.
    print("version propuesta:", estado["huella_nueva"])
    return {}


def supervisar(estado: EstadoDespliegue):
    #Aquí se detiene el grafo: nada de lo que sigue corre sin una persona.
    decision = interrupt({
        "motivo": MOTIVO,
        "huella_propuesta": estado["huella_nueva"],
    })
    return {"aprobado": decision}


def aplicar(estado: EstadoDespliegue):
    #Maneja los dos caminos: el rechazo es una decisión, no un error.
    if estado["aprobado"]:
        print("version", estado["huella_nueva"], "activada")
    else:
        print("version", estado["huella_nueva"], "rechazada, se mantiene la anterior")
    return {}


def construir_grafo(checkpointer=None):
    """Compila el grafo de despliegue con el checkpointer que se le pase."""
    grafo = StateGraph(EstadoDespliegue)
    grafo.add_node("proponer", proponer)
    grafo.add_node("supervisar", supervisar)
    grafo.add_node("aplicar", aplicar)
    grafo.add_edge(START, "proponer")
    grafo.add_edge("proponer", "supervisar")
    grafo.add_edge("supervisar", "aplicar")
    grafo.add_edge("aplicar", END)
    return grafo.compile(checkpointer=checkpointer or InMemorySaver())


@contextmanager
def abrir_checkpointer_durable(ruta_db):
    """Abre un checkpointer SQLite que sobrevive al cierre del proceso."""
    conexion = sqlite3.connect(str(ruta_db), check_same_thread=False)
    try:
        yield SqliteSaver(conexion)
    finally:
        conexion.close()


def nuevo_thread_id(prefijo="despliegue"):
    #Un hilo por solicitud: dos aprobaciones pendientes no se pisan.
    return f"{prefijo}-{uuid.uuid4().hex[:8]}"


def resolver(app, config, aprobar):
    """Reanuda la aprobación pendiente del hilo con una decisión booleana."""
    snapshot = app.get_state(config)
    if not snapshot.next:
        raise ValueError("este thread_id no tiene ninguna aprobacion pendiente")
    if not isinstance(aprobar, bool):
        raise TypeError("la decision tiene que ser True o False, no un texto")
    return app.invoke(Command(resume=aprobar), config=config)


def registrar_decision(ruta, thread_id, huella, aprobado):
    """Agrega la decisión al registro de supervision, en JSON por línea."""
    entrada = {
        "ts": datetime.now().isoformat(timespec="seconds"),
        "thread_id": thread_id,
        "huella_prompt": huella,
        "aprobado": aprobado,
        "motivo": MOTIVO,
    }
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("a", encoding="utf-8") as fichero:
        fichero.write(json.dumps(entrada, ensure_ascii=False) + "\n")
    return entrada


if __name__ == "__main__":
    from registro_prompts import construir_registro

    huella = construir_registro().ultima("prompt_sistema_hotel_amaru")["huella"]
    app_despliegue = construir_grafo()

    #Camino de aprobación: el grafo queda interrumpido y luego se reanuda.
    config_ok = {"configurable": {"thread_id": nuevo_thread_id()}}
    resultado = app_despliegue.invoke(
        {"huella_nueva": huella, "aprobado": False}, config=config_ok
    )
    print("pendiente:", app_despliegue.get_state(config_ok).interrupts[0].value)
    print("tras aprobar:", resolver(app_despliegue, config_ok, True)["aprobado"])
    registrar_decision(RUTA_REGISTRO, config_ok["configurable"]["thread_id"], huella, True)

    #Camino de rechazo: hilo nuevo, porque el anterior ya está resuelto.
    config_no = {"configurable": {"thread_id": nuevo_thread_id()}}
    app_despliegue.invoke({"huella_nueva": huella, "aprobado": False}, config=config_no)
    print("tras rechazar:", resolver(app_despliegue, config_no, False)["aprobado"])
    registrar_decision(RUTA_REGISTRO, config_no["configurable"]["thread_id"], huella, False)

    #Una segunda aprobación sobre el mismo hilo no procede y se detiene.
    try:
        resolver(app_despliegue, config_no, True)
    except ValueError as error:
        print("ValueError:", error)
