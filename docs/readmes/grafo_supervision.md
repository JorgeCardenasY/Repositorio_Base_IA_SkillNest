# grafo_supervision.py

**Ubicación:** [`src/grafo_supervision.py`](../../src/grafo_supervision.py)

## Qué hace

Pone una persona entre la propuesta de una versión nueva de prompt y su activación. El grafo tiene tres nodos —`proponer`, `supervisar`, `aplicar`— y el del medio llama a `interrupt()`: nada de lo que sigue corre hasta que alguien reanuda el hilo con `Command(resume=True/False)`.

Versionar el prompt permite auditar después; esto resuelve el problema anterior: activar una versión en producción es una acción de alto riesgo que no debería dispararse sola. Cada decisión —aprobada o rechazada— se agrega a `docs/registro_supervision.jsonl` con la huella del prompt, el `thread_id` y el motivo.

## Uso

```bash
python src/grafo_supervision.py
```

Salida real (sin red: el grafo vive en memoria y la huella sale de `registro_prompts`):

```
version propuesta: 907d6f695e74
pendiente: {'motivo': 'aprobar nueva version de prompt en produccion', 'huella_propuesta': '907d6f695e74'}
version 907d6f695e74 activada
tras aprobar: True
version propuesta: 907d6f695e74
version 907d6f695e74 rechazada, se mantiene la anterior
tras rechazar: False
ValueError: este thread_id no tiene ninguna aprobacion pendiente
```

## Qué hace por dentro

| Pieza | Qué hace |
| --- | --- |
| `supervisar()` | El nodo que llama a `interrupt()` con el motivo y la huella propuesta; el grafo se detiene ahí |
| `construir_grafo()` | Compila el grafo con el checkpointer que se le pase; por defecto, memoria |
| `abrir_checkpointer_durable()` | Un `SqliteSaver` para que la aprobación pendiente sobreviva a un reinicio del proceso |
| `nuevo_thread_id()` | Un hilo por solicitud, con prefijo y ocho caracteres aleatorios |
| `resolver()` | Reanuda con una decisión **booleana**, después de comprobar que el hilo tiene algo pendiente |
| `registrar_decision()` | Agrega la decisión al JSONL con fecha, huella y motivo |

## Ojo con

- **`Command(resume="no")` activaría la versión**, porque un texto no vacío es verdadero en Python. Por eso `resolver()` comprueba `isinstance(aprobar, bool)` y lanza `TypeError` con cualquier otra cosa.
- **Reutilizar un `thread_id` ya resuelto no vuelve a pedir aprobación:** el grafo no pasa otra vez por el `interrupt`. De ahí `nuevo_thread_id()` por solicitud y el `ValueError` de la segunda reanudación.
- **El rechazo es una decisión, no un error.** `aplicar()` trata los dos caminos y registra los dos; el registro conserva que se rechazó, que es lo que después permite auditar por qué no se activó una versión.
- **El checkpointer durable es opcional:** con memoria, una aprobación pendiente se pierde al reiniciar el proceso. En producción se abre con `abrir_checkpointer_durable()`.
- **Ejecutar el `__main__` escribe dos líneas en `docs/registro_supervision.jsonl`** con la fecha real. Son decisiones de una demostración, no de producción; si se corren muchas veces, el archivo crece con entradas de prueba.

Atte.-</br>
_Jorge Cárdenas Yañez_
