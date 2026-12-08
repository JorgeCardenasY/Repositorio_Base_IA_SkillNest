# verificar_dockerfile.py

**Ubicación:** [`verificar_dockerfile.py`](../../verificar_dockerfile.py)

## Qué hace

Revisa la receta de una imagen contra siete reglas, sin construir nada: lee el `Dockerfile` como texto y comprueba el orden de sus instrucciones. Acepta la ruta de otro `Dockerfile`, así que sirve para el de la API y para el de `interfaz/`.

## Uso

```bash
python verificar_dockerfile.py                     # el Dockerfile de la raíz
python verificar_dockerfile.py interfaz/Dockerfile # el de la interfaz
```

Salida esperada:

```
PASA  DF-1 imagen base con version fija -> imagen base python:3.11-slim
PASA  DF-2 dependencias antes del codigo -> requirements, pip install y despues el codigo
PASA  DF-3 el servicio escucha hacia afuera -> el comando escucha en 0.0.0.0
PASA  DF-4 usuario sin privilegios -> corre como app
PASA  DF-5 sin secretos en la imagen -> ningun ENV ni ARG con nombre de secreto
PASA  DF-6 .dockerignore con lo sensible -> .dockerignore excluye .env, .git y .venv
PASA  DF-7 comprobacion de salud -> HEALTHCHECK declarado

7 de 7 reglas cumplidas
```

## Qué hace por dentro

| Id | Qué comprueba |
| --- | --- |
| DF-1 | `FROM` con versión concreta, sin `latest` ni etiqueta vacía |
| DF-2 | `COPY requirements.txt` y `pip install` aparecen antes de copiar el código |
| DF-3 | El comando de arranque escucha en `0.0.0.0`, no en `127.0.0.1` |
| DF-4 | Hay `USER` y no es `root` |
| DF-5 | Ningún `ENV` o `ARG` tiene nombre de secreto |
| DF-6 | Existe un `.dockerignore` y excluye `.env`, `.git` y `.venv` |
| DF-7 | Hay `HEALTHCHECK` |

`instrucciones()` parte el archivo en instrucciones, uniendo las líneas de continuación, para que la comparación de orden no dependa del formato. `ignora_lo_sensible()` busca el `.dockerignore` **junto al `Dockerfile` revisado** (`interfaz/.dockerignore` para `interfaz/Dockerfile`), porque cada imagen se construye desde su propia carpeta y un `.dockerignore` en la raíz no la afectaría.

## Qué recibe y qué devuelve

Recibe la ruta del `Dockerfile` (por omisión, `Dockerfile`) y devuelve `True`/`False` en `ejecutar()`, con una línea por regla y el código de salida 0 o 1. Cada regla es una función que recibe las instrucciones y devuelve `(ok, evidencia)`.

## Ojo con

- **No construye la imagen**: comprueba la receta. Que la imagen funcione lo dicen `verificar_imagen.py` y `verificar_stack.py`.
- DF-2 es una comparación de posiciones: si alguien mueve el `COPY servicio/` antes del `pip install`, la regla falla aunque la imagen se construya bien (y tardará mucho más en cada cambio).
- DF-6 mira el `.dockerignore` de la carpeta del `Dockerfile`, no el de la raíz: un archivo en el sitio equivocado no cuenta.
- DF-5 se apoya en los nombres de las variables: una clave escrita literalmente sin `ENV` no la detecta; de eso se ocupa `buscar_secretos.py`.

Atte.-</br>
_Jorge Cárdenas Yañez_
