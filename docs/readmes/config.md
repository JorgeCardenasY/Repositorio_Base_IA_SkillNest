# servicio/config.py

**Ubicación:** [`servicio/config.py`](../../servicio/config.py)

## Qué hace

Es el único lugar donde el servicio lee el entorno. Define tres funciones y una excepción, y separa lo que **no** es secreto (el entorno de ejecución) de lo que sí (la clave del modelo). Nada se lee al importar el módulo: la lectura ocurre cuando alguien llama a la función.

## Uso

```python
from servicio.config import clave_modelo, entorno, modelo_configurado

entorno()          # 'desarrollo' si ENTORNO no está definida
modelo_configurado()  # True o False; nunca dice cuál es la clave
clave_modelo()     # la clave, o ConfiguracionIncompleta si falta
```

## Qué hace por dentro

| Función | Qué devuelve | Si falta la variable |
| --- | --- | --- |
| `entorno()` | El valor de `ENTORNO` | `'desarrollo'`, porque tiene valor por omisión |
| `modelo_configurado()` | `True` si hay `GEMINI_API_KEY` | `False`, sin revelar nada |
| `clave_modelo()` | El valor de `GEMINI_API_KEY` | Lanza `ConfiguracionIncompleta` con un mensaje claro |

`ConfiguracionIncompleta` hereda de `Exception` a propósito: no es un error de programación, es una condición del entorno, y el servicio puede seguir respondiendo `/salud` cuando ocurre.

## Qué recibe y qué devuelve

No recibe argumentos: lee `os.environ` en el momento de la llamada, así que un cambio del entorno se ve en la siguiente consulta sin reiniciar. `GET /salud` usa `entorno()` y `modelo_configurado()` y publica el resultado como `entorno` y `modelo: configurado|sin clave`.

## Ojo con

- **La lectura perezosa es el punto**: si la clave se leyera en una línea suelta al principio del archivo, el servicio no arrancaría en un equipo sin la variable y quien revise el proyecto no vería ni `/docs` ni `/salud`.
- `clave_modelo()` no tiene valor por omisión porque no existe un valor razonable para un secreto; un valor de ejemplo en el código acabaría en la imagen.
- `modelo_configurado()` es lo único que debe llegar a una respuesta HTTP: el valor de la clave no se imprime ni en los errores.
- `compose.yaml` pasa `GEMINI_API_KEY` desde el `.env` con `${GEMINI_API_KEY:-}`; si el `.env` no la define, la variable llega vacía y el servicio arranca igual.

Atte.-</br>
_Jorge Cárdenas Yañez_
