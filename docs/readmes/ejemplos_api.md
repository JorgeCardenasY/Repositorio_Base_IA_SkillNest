# ejemplos_api.py

**Ubicación:** [`ejemplos_api.py`](../../ejemplos_api.py)

## Qué hace

Es la lista de peticiones que ilustran la API, sin ninguna respuesta. Cada ejemplo dice qué método, qué ruta y, si lleva, qué cuerpo JSON. Las respuestas las produce el servicio cada vez que se genera [`docs/api.md`](../api.md), así que no pueden quedar viejas.

Siete ejemplos: uno por cada caso feliz que se puede ejecutar sin clave y uno por cada tipo de error que el contrato declara.

## Uso

No se ejecuta solo. Lo lee [`generar_api_md.py`](generar_api_md.md):

```bash
python generar_api_md.py              # escribe docs/api.md con estas peticiones
python generar_api_md.py --comprobar  # falla si el documento quedó viejo
```

Para agregar un ejemplo, se copia un bloque y se cambian `id`, `titulo`, `metodo` y `ruta`. El `id` es lo que ordena el documento, y el título se lee como frase, no como etiqueta.

## Qué lleva cada ejemplo

| Clave | Obligatoria | Qué es |
| --- | --- | --- |
| `id` | sí | `E-01`; es el número con el que aparece en el documento |
| `titulo` | sí | Qué se ve, escrito como frase: «Un documento que existe» |
| `metodo` | sí | `GET` o `POST`, en mayúsculas |
| `ruta` | sí | La ruta concreta; `/documentos/03_horarios.md`, no la plantilla |
| `json` | no | El cuerpo que se envía; solo lo llevan los `POST` |

## Qué hay dentro

| Id | Petición | Estado que provoca |
| --- | --- | --- |
| E-01 | `GET /salud` | 200 |
| E-02 | `GET /documentos` | 200 |
| E-03 | `GET /documentos/03_horarios.md` | 200 |
| E-04 | `GET /documentos/99_inventado.md` | 404 |
| E-05 | `GET /documentos/1001` | 422 |
| E-06 | `POST /consulta` con `question` | 422 |
| E-07 | `POST /consulta` con `pregunta: "ok"` | 422 |

## Ojo con

- **Ningún ejemplo guarda su respuesta.** Si alguien «arregla» una respuesta aquí, el generador la ignora: la respuesta sale de ejecutar la petición.
- **`POST /consulta` no tiene ejemplo de éxito a propósito.** Responder 200 exige `GEMINI_API_KEY` y el índice de `vectorstore/`; un ejemplo así haría que `docs/api.md` cambiara según la máquina y que `--comprobar` dejara de significar algo. El generador lo avisa en la sección de esa operación.
- **E-04 es un caso legítimo que parece un error**: el nombre tiene el formato del corpus y el documento no existe. Se muestra para que quien integre sepa distinguir 404 de 422.
- **Una ruta nueva sin ejemplo rompe el generador**: `sin ejemplos: GET /version`. Es a propósito: una operación sin ejemplo es una operación sin documentar.

Atte.-</br>
_Jorge Cárdenas Yañez_
