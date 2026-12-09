# verificar_servicio.py

**Ubicación:** [`verificar_servicio.py`](../../verificar_servicio.py)

## Qué hace

Verifica el servicio contra los **criterios de aceptación de la ficha propia** (`docs/ficha_diseno_funcional.md`, CA-01 a CA-04) y contra dos comprobaciones de documentación. Usa el cliente de pruebas de FastAPI, que llama a la aplicación directamente y sin servidor, así que no hace falta levantar uvicorn.

## Uso

```bash
python verificar_servicio.py
```

Salida esperada:

```
PASA  DOC-1 documentacion en /docs -> rutas documentadas: ['/consulta', '/documentos', '/documentos/{nombre}', '/salud']
PASA  DOC-2 campos documentados -> todos los campos tienen descripcion
PASA  CA-01 respuesta con respuesta y fuentes -> estado 200, campos ['fuentes', 'respuesta']
PASA  CA-02 horario 15:00 en la respuesta -> respuesta: El check-in es a partir de las 15:00 [1]. ...
PASA  CA-03 fuente 03_horarios.md -> fuentes: ['03_horarios.md']
PASA  CA-04 fuera del corpus: no inventa -> estado 200, fuentes: []

6 de 6 comprobaciones cumplidas
```

## Qué hace por dentro

| Id | Qué comprueba |
| --- | --- |
| DOC-1 | `/docs` responde 200 y las rutas del OpenAPI |
| DOC-2 | Todos los campos de los modelos tienen `description` |
| CA-01 | `POST /consulta` responde 200 con `respuesta` y `fuentes` |
| CA-02 | La respuesta contiene `15:00`, el horario del corpus |
| CA-03 | `fuentes` incluye `03_horarios.md` |
| CA-04 | Fuera del corpus declara que no encuentra y no cita fuentes |

Cada función devuelve `(ok, evidencia)`. `ejecutar` recorre la lista `COMPROBACIONES`; una excepción cuenta como falla y su mensaje se muestra como evidencia. Termina con código 0 si todo se cumple y 1 si algo falla.

`respuesta_checkin()` guarda la respuesta a la pregunta del check-in en `_cache`: CA-01, CA-02 y CA-03 miran el mismo dato desde tres ángulos, y así se paga una sola generación en lugar de tres.

## Qué recibe y qué devuelve

`ejecutar(comprobaciones)` devuelve `True`/`False` e imprime una línea por comprobación. Los criterios no son los de la ficha de ejemplo de la lección, sino los de `docs/ficha_diseno_funcional.md`.

## Ojo con

- **Gasta cuota**: CA-01 a CA-03 comparten una generación y CA-04 corta por umbral sin generar. Aun así, cada corrida son dos embeddings y una generación.
- Si el índice de `vectorstore/` no existe, CA-01 a CA-03 fallan con un error de índice, no con un mensaje de criterio incumplido.
- CA-04 depende del umbral de `logica.py`: subirlo de más haría que preguntas válidas respondieran "no encuentro"; bajarlo, que una pregunta fuera del corpus pasara al modelo.
- DOC-2 recorre una lista fija de modelos: al agregar uno nuevo hay que sumarlo a `modelos`, o queda sin revisar.
- Se ejecuta desde la raíz: importa el paquete `servicio`.

Atte.-</br>
_Jorge Cárdenas Yañez_
