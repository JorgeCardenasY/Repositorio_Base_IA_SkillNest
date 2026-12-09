# servicio/logica.py

**Ubicación:** [`servicio/logica.py`](../../servicio/logica.py)

## Qué hace

Es la funcionalidad del hotel sin nada de HTTP: responde una pregunta con las fuentes que la respaldan y describe el corpus disponible. La recuperación y el prompt vienen de `src/` (unidad 2); este módulo agrega las dos piezas que solo necesita el servicio.

## Uso

```python
from servicio import logica

logica.responder("¿A qué hora puedo hacer el check-in?")
# {'respuesta': 'El check-in es a partir de las 15:00 [1]. ...',
#  'fuentes': ['03_horarios.md']}

logica.listar_documentos()      # catálogo del corpus, 10 entradas
logica.documento("03_horarios.md")   # un documento, o None
```

## Qué hace por dentro

1.- Agrega `src/` al `sys.path` con el mismo comentario que `app.py`, porque esos módulos usan imports _planos_.</br>
2.- **Umbral de similitud**: pide `similarity_search_with_score` y descarta los chunks cuya distancia supera `UMBRAL_DISTANCIA` (0,62). Si no queda ninguno, responde `SIN_RESPUESTA` **sin llamar al modelo**: eso es CA-04.</br>
3.- **Prompt y citas**: usa `formatear_contexto` y `PROMPT_TEMPLATE` de `src/recuperacion.py`, tal cual.</br>
4.- **Normalización del texto**: `texto_de` convierte el contenido del modelo (cadena, diccionario o lista de bloques) en una cadena, que es lo que declara el contrato.</br>
5.- Filtra las fuentes contra el catálogo real, para no citar un documento que el modelo se inventó.</br>

El umbral está medido sobre el índice de `vectorstore/`: check-in 0,42 y error 429 0,53 tienen respuesta en el corpus; traslado 0,70, gift cards 0,73 y mascotas 0,74 no la tienen.

## Qué recibe y qué devuelve

- `responder(pregunta, k=3, generador=None, store=None, umbral=0.62)` devuelve `{"respuesta": str, "fuentes": list[str]}`.
- `listar_documentos()` devuelve una lista de `{"nombre", "titulo", "seccion"}` ordenada por nombre de fichero.
- `documento(nombre)` devuelve ese diccionario o `None`; compara contra el catálogo, no contra el disco.
- `generador` y `store` permiten inyectar dobles en las pruebas: sin ellos se usan el modelo real y el índice persistido.

## Ojo con

- **Cada pregunta cubierta gasta cuota**: un embedding de la pregunta y una generación. Las que caen bajo el umbral solo gastan el embedding (y a veces ni eso, si el índice ya está abierto).
- El umbral es una decisión con datos, no un número redondo: si se reindexa el corpus o cambia el modelo de embeddings, hay que volver a medir las distancias antes de confiar en 0,62.
- `texto_de` existe porque `src/registro_rag.py` hace `str(respuesta.content)` y con Gemini eso deja `[{'type': 'text', ...}]` en el campo: el contrato es una cadena y aquí se cumple.
- `responder` no registra latencia ni costo en `registros_latencia_costo.jsonl`: ese registro es de `src/registro_rag.py`, que se ejecuta por línea de comandos.
- Los mensajes de `SIN_RESPUESTA` van sin tildes a propósito, para que el fragmento que buscan las pruebas sea estable.

Atte.-</br>
_Jorge Cárdenas Yañez_
