# servicio/cadena.py

**Ubicación:** [`servicio/cadena.py`](../../servicio/cadena.py)

## Qué hace

Recorre la cadena RAG del asistente y devuelve `(texto, fuentes)`: filtra la pregunta, recupera fragmentos del índice, comprueba el contrato del recuperador, descarta fragmentos con órdenes, arma el prompt con el contexto numerado, genera con el modelo, limpia la salida y verifica que la respuesta se apoye en lo recuperado. Es el único sitio donde vive esa secuencia; `logica.py` y la API la llaman, no la repiten.

También es dueña de `ModeloNoDisponible`, la excepción con la que la cadena dice que no puede trabajar por falta de clave o de proveedor. Vive aquí y no en `respaldo.py` porque `recuperar` la necesita antes de abrir el índice: sin `GEMINI_API_KEY` no hay embeddings de la pregunta. `errores.py` la traduce a `503` con `{codigo, mensaje}` y `respaldo.py` la reexporta para no romper a quien la importaba de allí.

## Uso

```bash
python -m servicio.cadena
```

Salida real (una consulta contra el índice ya construido; responde el modelo simulado, sin cuota de generación):

```
('El check-in es desde las 15:00 y el check-out es hasta las 12:00.', ['03_horarios.md'])
```

La pregunta también se puede hacer con el índice inyectado, que es lo que usan los escenarios:

```python
from servicio.cadena import ejecutar, ModeloSimulado

texto, fuentes = ejecutar("¿A qué hora es el check-in?", modelo=ModeloSimulado(), store=indice)
```

## Qué hace por dentro

| Pieza | Qué hace |
| --- | --- |
| `recuperar()` | Busca en el índice los `k` fragmentos más cercanos, los filtra por `UMBRAL_DISTANCIA` (0,62, medido) y devuelve `fuente` y `texto`, más `titulo` y `seccion` cuando el índice los trae. Sin clave falla con `ModeloNoDisponible` antes de tocar el índice |
| `construir_prompt()` | Numera el contexto con `formatear_contexto` —cada bloque con su cita: título, sección y fichero— y aplica la `INSTRUCCION`, que pide usar **todo** el contexto y citar la fuente entre corchetes |
| `generar()` | Acepta un doble con `generar` o un chat con `invoke`; sin modelo usa el simulado, nunca el real por descuido |
| `texto_de()` | Normaliza la respuesta del modelo y rechaza con `ContratoIncumplido` lo que llegue envuelto en otro tipo, en vez de devolver una cadena vacía |
| `sin_fragmentos_sospechosos()` | Descarta fragmentos que traen órdenes: la defensa contra la inyección indirecta por el corpus |
| `ejecutar()` | Orquesta los tres puntos de control —pregunta, fragmentos y salida— y comprueba el contrato en las dos fronteras |
| `ModeloSimulado` | Devuelve el primer párrafo útil de cada bloque del contexto; permite probar la cadena entera sin red ni cuota |

## Ojo con

- **Tres puntos de control del texto, en este orden:** pregunta (rechazo), fragmentos (contrato y filtro) y respuesta (limpieza y respaldo). El contrato se comprueba **antes** del filtro, para que un recuperador con otra forma falle nombrando al componente y no con un `KeyError`.
- **Sin fragmentos no se llama al modelo:** se responde `SIN_INFORMACION` y no se gasta cuota. Es lo que exige CA-04 y lo que evita responder con contexto que no sirve.
- **Una respuesta con una cifra o un documento que no están en el apoyo se descarta** y se convierte en `SIN_INFORMACION`; el registro guarda el código de la regla, nunca el dato inventado.
- **`k` menor que 1 es un error de quien llama**, no una búsqueda vacía: se levanta `ValueError` en vez de devolver cero fragmentos como si el corpus no cubriera la pregunta.
- **La cita del prompt y las `fuentes` de la API no son lo mismo.** El prompt lleva `[1] Horarios · check-in (03_horarios.md)` para que el modelo sepa qué cita; la respuesta del servicio sigue devolviendo los nombres de fichero en `fuentes`, que es el contrato del esquema.
- **El umbral 0,62 no es un número redondo elegido a gusto:** separa las preguntas cubiertas (check-in 0,42; error 429 0,53) de las que no (traslado 0,70; gift cards 0,73; mascotas 0,74). Si se cambia el modelo de embeddings, hay que volver a medirlo.

Atte.-</br>
_Jorge Cárdenas Yañez_
