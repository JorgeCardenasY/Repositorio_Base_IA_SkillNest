# servicio/main.py

**Ubicación:** [`servicio/main.py`](../../servicio/main.py)

## Qué hace

Es la capa HTTP del asistente del hotel: define la aplicación FastAPI y los cuatro endpoints que exponen la funcionalidad. No contiene lógica de negocio; cada ruta recibe datos ya validados, llama a una función de `logica.py` y devuelve el resultado con la forma de un modelo de `esquemas.py`.

## Uso

```bash
# Servicio en marcha, con recarga al guardar
uvicorn servicio.main:app --reload

# Documentación interactiva y esquema OpenAPI
# http://127.0.0.1:8000/docs
# http://127.0.0.1:8000/openapi.json
```

Endpoints:

| Método | Ruta | Qué devuelve |
| --- | --- | --- |
| GET | `/salud` | `{"estado": "ok"}`: comprobación de salud |
| POST | `/consulta` | La respuesta al huésped y las fuentes que la respaldan |
| GET | `/documentos` | El catálogo del corpus, con título y sección |
| GET | `/documentos/{nombre}` | Un documento concreto, o 404 si no está en el corpus |

## Qué hace por dentro

1.- Crea `app` con título, versión y descripción; esos textos son los que se leen en `/docs`.</br>
2.- Llama a `registrar(app)` de `errores.py` justo después: engancha los 422, 404, 405 y 500 al formato común.</br>
3.- Declara `responses=` con el modelo `Error` para que `/docs` muestre también los estados de fallo.</br>
4.- `POST /consulta` recibe un `Consulta` (ya validado por Pydantic) y delega en `logica.responder`.</br>
5.- `GET /documentos/{nombre}` valida el nombre con `Path(pattern=...)` y responde 404 cuando el documento no existe en el catálogo.</br>

## Qué recibe y qué devuelve

El cliente HTTP nunca ve un diccionario suelto: cada ruta declara `response_model`, así que la respuesta se valida y se documenta con el mismo modelo que el contrato. El cuerpo de error sale siempre de `errores.py`, con la forma `{codigo, mensaje}` y, en los 422, `campos`.

## Ojo con

- **Aquí no va lógica**: si un endpoint crece, lo que lo hace crecer pertenece a `logica.py`. Es lo que permite probar la funcionalidad sin HTTP.
- `uvicorn servicio.main:app` se ejecuta **desde la raíz** del repositorio. Dentro de `servicio/` falla con `ModuleNotFoundError: No module named 'servicio'`.
- La primera consulta abre el índice de `vectorstore/` y llama a Gemini: tarda más que `/salud`, que no toca nada.
- `GET /consulta` responde 405 y no 404 porque la ruta existe con otro método; el código `metodo_no_permitido` lo pone el manejador de errores.
- El 405 depende de que los manejadores estén registrados: si se comenta `registrar(app)`, los errores vuelven al formato por defecto de FastAPI.

Atte.-</br>
_Jorge Cárdenas Yañez_
