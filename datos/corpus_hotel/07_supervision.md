---
titulo: Supervisión humana antes de activar un prompt
fuente: src/grafo_supervision.py (código del repositorio)
seccion: supervision
---

# Supervisión humana antes de activar un prompt

Versionar un prompt permite auditar después qué instrucción generó una
respuesta. Pero activar una versión nueva en producción es una acción de alto
riesgo que no debería dispararse sola.

## Cómo funciona el grafo

construir_grafo arma un grafo de LangGraph con tres nodos: proponer, supervisar
y aplicar. El nodo proponer deja la huella de la versión candidata, supervisar
llama a interrupt() y detiene la ejecución, y aplicar activa la versión. El nodo
aplicar no corre hasta que una persona responde con Command(resume=True) o
Command(resume=False).

## Detalles que evitan errores silenciosos

Cada solicitud usa un thread_id propio, porque reutilizar un hilo ya resuelto
hace que el grafo no vuelva a pasar por la aprobación. Además, resolver
comprueba antes de reanudar que el hilo tenga algo pendiente y que la decisión
sea un booleano: Command(resume="no") activaría la versión, porque un texto no
vacío es verdadero en Python.

## Durabilidad de la decisión

El checkpointer en memoria es el comportamiento por defecto. Con
abrir_checkpointer_durable la aprobación se guarda en SQLite y sobrevive a un
reinicio del proceso. Cada decisión se anota en docs/registro_supervision.jsonl
con su thread_id, la huella aprobada y el resultado.
