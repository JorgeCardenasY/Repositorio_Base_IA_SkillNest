# evaluacion_recuperacion.py

**Ubicación:** [`src/evaluacion_recuperacion.py`](../../src/evaluacion_recuperacion.py)

## Qué hace

Mide la recuperación con números: corre un conjunto de preguntas etiquetadas a mano contra el índice real y calcula **precisión@k** y **recall@k**, dejando el resultado en `resultados_evaluacion.txt` para poder comparar la próxima vez que cambie un `chunk_size`, un `k` o el corpus.

## Uso

```bash
python src/evaluacion_recuperacion.py                        # k=3 + barrido de k
python src/evaluacion_recuperacion.py --k 5                  # otro k
python src/evaluacion_recuperacion.py --salida otra.txt      # otro archivo de registro
```

Salida real (corrida contra `vectorstore/`):

```
0.33  1.00  ¿A que hora es el check-in en el Hotel Amaru?
0.33  0.50  ¿Que pasa si la API responde con un error 429?
0.00  n/a  ¿Cual es la politica de cancelacion de vuelos de la aerolinea?

promedio -> precision: 0.333  recall: 0.955
Resultados guardados en resultados_evaluacion.txt

barrido de k (mismas 12 preguntas, un solo barrido del índice):
  k=1  precision: 0.667  recall: 0.636
  k=3  precision: 0.333  recall: 0.955
  k=5  precision: 0.200  recall: 0.955
```

## Qué hace por dentro

| Función | Entrada | Salida | Qué hace |
|---|---|---|---|
| `mapa_de_etiquetas(carpeta)` | `Path` | `dict[str, str]` | Traduce `fichero#posicion` (legible) al id SHA-256 del chunk. |
| `ids_relevantes(caso, mapa)` | `dict, dict` | `set[str]` | Ids que el caso marcó como relevantes; falla si una etiqueta no existe. |
| `precision_at_k(ids, relevantes)` | `list, set` | `float` | Fracción de los recuperados que son relevantes. |
| `recall_at_k(ids, relevantes)` | `list, set` | `float \| None` | Fracción de los relevantes recuperados; `None` si el caso no etiqueta nada. |
| `promediar(valores)` | iterable | `float` | Promedio que ignora los `None` y no divide por cero. |
| `evaluar_recuperacion(store, casos, k)` | store | `(list, float, float)` | Corre cada caso y devuelve resultados y promedios. |
| `barrido_de_k(store, casos, valores)` | store | `list[dict]` | Evalúa k=1,3,5 recuperando el máximo **una sola vez**. |
| `escribir_resultado(...)` | resultados | `Path` | Guarda fecha, configuración, una línea por caso y el promedio. |

El conjunto `CASOS` tiene 12 preguntas sobre zonas distintas del corpus, más un **control negativo** (una pregunta que el corpus no puede responder) que se reporta como `n/a` y queda fuera del promedio de recall.

## Ojo con

- **Las etiquetas se leen en el corpus, no en la salida del retriever.** Etiquetar después de ver qué devuelve el índice invalida la evaluación completa: se estaría midiendo el número contra sí mismo.
- **`recall` menor que `precision` con un solo relevante por caso** es señal de que `k` no coincide entre la recuperación y la evaluación, o de que un id está mal escrito.
- **`precision` y `recall` fuera de `[0.0, 1.0]`** no es un problema de fórmula: es un error al armar `ids_relevantes` o `ids_recuperados`.
- **Un recall alto no dice nada de la respuesta generada**: mide la recuperación, no el uso que el modelo hace del contexto. Son dos problemas con diagnósticos distintos.
- `barrido_de_k` recupera el máximo una vez y recorta: sin eso, evaluar tres valores de `k` multiplicaría por tres las llamadas de embeddings.
- La línea `Configuracion:` del archivo se escribe con los parámetros de la corrida; **no se lee del índice**, es el registro de con qué se midió.

Atte.-</br>
_Jorge Cárdenas Yañez_
