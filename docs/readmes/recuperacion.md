# recuperacion.py

**Ubicación:** [`src/recuperacion.py`](../../src/recuperacion.py)

## Qué hace

Es la mitad de "recuperar" del flujo RAG: busca en el índice los fragmentos más parecidos a la pregunta, los numera y arma el prompt que se le entrega al modelo con la instrucción de citar la fuente de cada afirmación.

## Uso

```bash
python src/recuperacion.py   # dos preguntas de ejemplo, con sus citas
```

Salida real:

```
¿A que hora puedo hacer el check-in en el Hotel Amaru?
citas: {1: 'Horarios de check-in y check-out · horarios (03_horarios.md)', 2: 'Ubicación y contacto · ubicacion (02_ubicacion_contacto.md)', 3: 'Tipos de habitación · habitaciones (01_habitaciones.md)'}
primer bloque: [1] # Horarios de check-in y check-out
```

Como biblioteca:

```python
from recuperacion import construir_prompt

prompt, citas = construir_prompt("¿Que pasa si la API responde con un error 429?", k=3)
print(citas)  # {1: 'Reintentos y clasificación de errores del cliente · cliente (05_cliente_reintentos.md)', ...}
```

## Qué hace por dentro

| Función | Entrada | Salida | Qué hace |
|---|---|---|---|
| `cita_de_chunk(chunk)` | `Document` | `str` | Arma la etiqueta `Titulo · seccion (fuente.md)`; con un índice viejo, solo el fichero. |
| `formatear_contexto(chunks)` | `list[Document]` | `(str, dict[int, str])` | Numera los chunks desde 1 (`[1] Titulo · seccion (fuente) texto`) y devuelve el mapa `numero -> etiqueta`. |
| `recuperar(pregunta, persist, k, store)` | `str` | `list[Document]` | `similarity_search` sobre el índice; `store` permite inyectarlo en pruebas. |
| `construir_prompt(pregunta, persist, k, store)` | `str` | `(str, dict[int, str])` | Recupera, formatea el contexto y aplica `PROMPT_TEMPLATE`. |
| `citas_de_respuesta(texto)` | `str` | `list[int]` | Números citados en una respuesta, en orden de aparición. |
| `citas_invalidas(texto, citas)` | `str, dict` | `list[int]` | Números citados que no corresponden a ningún chunk entregado. |
| `descartar_citas_invalidas(texto, citas)` | `str, dict` | `(str, list[int])` | Quita del texto esas citas y reporta cuáles eran. |

`PROMPT_TEMPLATE` pide dos cosas: citar cada afirmación con `[n]` y admitir explícitamente cuando el contexto no alcanza. La garantía no está en el modelo, está en la instrucción.

## Ojo con

- **Aquí se reconecta, no se reindexa**: `recuperar` llama a `abrir_indice`. Usar `from_documents` recalcularía embeddings ya persistidos en cada pregunta y gastaría cuota sin necesidad.
- **El modelo puede inventar un `[7]` cuando sólo recibió tres fragmentos.** `descartar_citas_invalidas` existe para eso: una cita a una fuente inexistente es una afirmación sin respaldo, no una errata, y no puede quedar en la salida.
- **La cita dice título y sección, no solo el fichero.** `cita_de_chunk` los toma de la metadata que escribe `indexar_corpus.trocear`, y el contexto los repite delante de cada bloque para que el modelo sepa de dónde sale lo que cita. Con un índice anterior a la unidad 2.5, sin esas claves, la cita queda en el fichero.
- **`SIN_FUENTE = "desconocida"`** aparece si un chunk llega sin la clave `fuente` (índice viejo, sin metadata). Con el índice actual no ocurre; hay una prueba que lo comprueba.
- **`k` se valida**: `k < 1` lanza `ValueError` en vez de devolver una lista vacía que parecería "no hay resultados".
- La pregunta viaja al prompt tal cual llegó: si se recorta o se reformula, deja de ser auditable qué se preguntó y qué se respondió.

Atte.-</br>
_Jorge Cárdenas Yañez_
