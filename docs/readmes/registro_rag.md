# registro_rag.py

**Ubicación:** [`src/registro_rag.py`](../../src/registro_rag.py)

## Qué hace

Instrumenta una consulta RAG completa —recuperación, armado del prompt y generación— midiendo **tiempo por etapa** y los **tokens reales** que informa la API, y deja una línea por consulta en `registros_latencia_costo.jsonl`.

## Uso

```bash
python src/registro_rag.py
```

Salida real (4 consultas contra el índice persistido, con `gemini-3.6-flash`):

```
k=3  input_tokens=359  total=5445.4 ms  costo=$0.00012560  ¿A que hora es el check-in en el Hotel A
k=6  input_tokens=490  total=5562.31 ms  costo=$0.00018730  ¿A que hora es el check-in en el Hotel A
k=3  input_tokens=305  total=5408.76 ms  costo=$0.00018620  ¿Que pasa si la API responde con un erro
k=3  input_tokens=242  total=6934.2 ms  costo=$0.00022430  ¿Que diferencia hay entre la habitacion
```

La misma pregunta con `k=3` y con `k=6` sube de 359 a 490 tokens de entrada: `k` impacta el costo, medido.

## Qué hace por dentro

| Función | Entrada | Salida | Qué hace |
|---|---|---|---|
| `medir(tiempos, etapa)` | `dict, str` | contexto | Acumula en `tiempos[etapa]` los segundos del bloque, incluso si falla. |
| `costo_de(tokens)` | `dict \| None` | `float` | Traduce `usage_metadata` al formato de `calcular_costo`, con las tarifas del repo. |
| `registrar_consulta(pregunta, k, store, generador, origen)` | `str` | `dict` | Corre la consulta y devuelve el registro medido. |
| `anotar(registro, archivo)` | `dict` | `Path` | Añade una línea JSON al final, sin reescribir lo anterior. |
| `leer_registros(archivo)` | `Path` | `list[dict]` | Lee el JSON Lines completo. |
| `resumen(registros)` | `list[dict]` | `dict` | Latencia media, latencia de generación y costo total. |

Cada línea lleva `timestamp`, `pregunta`, `k`, `modelo`, `origen`, `tiempos_ms` (con `embed_y_busqueda` y `generacion`), `tiempo_total_ms`, `tokens`, `costo_usd`, `fuentes` y `respuesta`.

## Ojo con

- **`origen: real | simulado` en cada línea.** Las corridas de prueba se anotan como `simulado`; mezclar datos descartables con mediciones reales sin distinguirlos arruina la comparación futura.
- **La tarifa no se inventa aquí**: sale de `PRECIO_ENTRADA_GEMINI` y `PRECIO_SALIDA_GEMINI` de `comparativa_pricing_hotel`, y la fórmula de `calcular_costo`. Cambiar precios en un solo sitio.
- **Una sola consulta no es una muestra.** Para hablar del costo típico hay que correr varias preguntas de distinto largo y distinto `k`; una corrida aislada describe esa consulta, no el sistema.
- **`tokens: null` no es un bug**: significa que esa consulta puntual no trajo datos de uso, y en ese caso el costo queda en `0.0`.
- La generación domina la latencia (≈4,4 s de 5,8 s de media): si se quiere mejorar la latencia percibida, ahí está el cuello de botella, no en la búsqueda vectorial local.
- Los tiempos y tokens de una corrida no se reproducen exactos entre ejecuciones: la red no es determinista. Lo que sí se mantiene es el `k` → `input_tokens`.

Atte.-</br>
_Jorge Cárdenas Yañez_
