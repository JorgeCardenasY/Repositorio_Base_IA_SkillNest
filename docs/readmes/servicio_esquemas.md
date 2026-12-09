# servicio/esquemas.py

**Ubicación:** [`servicio/esquemas.py`](../../servicio/esquemas.py)

## Qué hace

Define el contrato del servicio: un modelo Pydantic por cada cosa que cruza la API. Aquí viven las restricciones, no en `main.py`, de modo que la entrada se rechaza antes de llegar a la lógica y el 422 trae el nombre del campo y el problema.

## Uso

```python
from servicio.esquemas import Consulta

Consulta(pregunta="  ¿A qué hora es el check-in?  ").pregunta
# '¿A qué hora es el check-in?'  <- strip_whitespace

Consulta(pregunta="   ")   # ValidationError: at least 3 characters
Consulta(pregunta="a" * 600)   # ValidationError: at most 500 characters
```

## Qué hace por dentro

| Modelo | Campos | Para qué |
| --- | --- | --- |
| `Consulta` | `pregunta` | Lo que entra por `POST /consulta` |
| `Respuesta` | `respuesta`, `fuentes` | Lo que sale de `POST /consulta` |
| `Documento` | `nombre`, `titulo`, `seccion` | Cada entrada del catálogo |
| `Salud` | `estado` | Respuesta de `/salud` |
| `Error` | `codigo`, `mensaje`, `campos` | Formato común de los errores |
| `CampoInvalido` | `campo`, `problema` | Cada entrada de `campos` |

`pregunta` usa `Annotated[str, StringConstraints(...)]` con `strip_whitespace=True`, `min_length=3` y `max_length=500`. El `strip` es lo que hace que `"   "` (tres espacios) sea rechazado: sin él, pasa la longitud y llega al modelo.

## Qué recibe y qué devuelve

Los modelos no ejecutan nada: solo describen y validan. `main.py` los usa como `response_model` y `Error` también en `responses=`, así que `/docs` documenta la misma forma que se valida.

## Ojo con

- `MINIMO_PREGUNTA` y `MAXIMO_PREGUNTA` son constantes del módulo: si cambia el mínimo, la tabla de `casos.py` espera el mensaje `at least N characters` y hay que ajustar la tabla también.
- Los mensajes de validación que se comprueban vienen de Pydantic y están en inglés (`String should have at least 3 characters`). No se traducen: son el texto que `errores.py` copia como `problema`, y traducirlos rompería los casos.
- Todo campo lleva `description`: `verificar_servicio.py` (DOC-2) falla si alguno no la tiene.
- `Respuesta.respuesta` es una cadena, no una lista de bloques: la conversión la hace `logica.texto_de`.

Atte.-</br>
_Jorge Cárdenas Yañez_
