# servicio/errores.py

**Ubicación:** [`servicio/errores.py`](../../servicio/errores.py)

## Qué hace

Da **un único formato** a todos los errores del servicio: `{codigo, mensaje}` y, solo en los 422, `campos` con el nombre del campo y el problema. El estado HTTP no cambia; lo que cambia es el cuerpo.

## Uso

```python
from servicio.errores import registrar

registrar(app)   # se llama justo después de crear la app
```

Antes y después del cambio, para un cuerpo que no es JSON:

```bash
curl -s -X POST http://127.0.0.1:8000/consulta -H "Content-Type: application/json" -d '{"pregunta": '

# Sin registrar(app): {"detail":[{"type":"json_invalid","loc":["body",0],...}]}
# Con registrar(app): {"codigo":"entrada_invalida","mensaje":"La peticion no cumple el formato esperado.","campos":[{"campo":"cuerpo","problema":"JSON decode error"}]}
```

## Qué hace por dentro

1.- `error(estado, codigo, mensaje, **extra)` es el molde: arma el `JSONResponse` con el estado y el cuerpo.</br>
2.- `entrada_invalida` atiende los 422: recorre los errores de Pydantic y se queda con `campo` y `problema`, sin copiar el valor recibido.</br>
3.- `error_http` atiende los estados que lanzan las rutas (404, 405 y los que se agreguen a `CODIGOS`).</br>
4.- `error_interno` atiende el 500: escribe el detalle en el log del servidor y devuelve un mensaje genérico.</br>
5.- `registrar(app)` engancha los tres manejadores.</br>

En `entrada_invalida`, las posiciones numéricas del `loc` se descartan; por eso un cuerpo que no es JSON se informa como el campo `cuerpo` y no como un `0` sin significado.

## Qué recibe y qué devuelve

Los manejadores reciben `(request, exc)` y devuelven `JSONResponse`. `CODIGOS` traduce estado a código estable: `404 -> no_encontrado`, `405 -> metodo_no_permitido`; cualquier otro estado cae en `http_<estado>`.

## Ojo con

- `codigo` es el campo que compara un programa; `mensaje` es para una persona. Cambiar un código rompe a quien lo compara (y a los casos de `casos.py`, que buscan esos fragmentos).
- El 500 **no** devuelve `str(exc)`: podría llevar rutas o datos internos. El detalle queda en el log como nombre de la excepción.
- El orden de registro importa: `Exception` se registra al final, como red de seguridad para lo que nadie previó.
- Un 405 exige que la ruta exista con otro método: `GET /consulta` da 405, `GET /ruta-inexistente` da 404. Los dos pasan por este módulo.
- Los mensajes van sin tildes porque los casos los buscan como fragmento literal.

Atte.-</br>
_Jorge Cárdenas Yañez_
