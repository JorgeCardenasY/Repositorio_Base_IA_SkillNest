# verificar_imagen.py

**Ubicación:** [`verificar_imagen.py`](../../verificar_imagen.py)

## Qué hace

Comprueba la imagen de la API **sola**, sin composición: arranca un contenedor con la imagen, en el puerto `8099` y con un volumen para el índice, y desde fuera revisa salud, usuario, contenido, casos y estado de salud. Al terminar, apaga y borra su propio contenedor y su volumen.

## Uso

```bash
docker build -t hotel-amaru/api:0.1 .
python verificar_imagen.py
```

Salida esperada (resumida):

```
PASA  IMG-1 imagen construida -> hotel-amaru/api:0.1
PASA  IMG-2 /salud responde -> estado ok
PASA  IMG-3 proceso sin privilegios -> uid 10001
PASA  IMG-4 imagen sin .env ni .git -> no aparecen en /app
PASA  IMG-5 los 15 casos del hotel pasan -> 15 de 15
PASA  IMG-6 Docker marca el contenedor sano -> healthy

6 de 6 comprobaciones cumplidas
```

## Qué hace por dentro

| Id | Qué comprueba |
| --- | --- |
| IMG-1 | `docker image inspect` encuentra la imagen |
| IMG-2 | `/salud` responde 200 en el puerto publicado |
| IMG-3 | El proceso corre con uid distinto de 0 |
| IMG-4 | No hay `.env` ni `.git` dentro de `/app` |
| IMG-5 | La tabla de `casos.py` pasa completa contra el contenedor |
| IMG-6 | El `HEALTHCHECK` deja el contenedor en `healthy` |

`arrancar()` crea el contenedor con `--rm` y un volumen nombrado en `/app/vectorstore`; `esperar()` hace sondeos hasta que `/salud` responde, con un límite de 20 segundos. `docker()` centraliza las llamadas y devuelve la salida como texto.

## Qué recibe y qué devuelve

No recibe argumentos: usa la imagen `hotel-amaru/api:0.1` y el puerto `8099`, para no chocar con la composición. `ejecutar()` imprime una línea por comprobación, apaga el contenedor al final y devuelve el código 0 o 1.

## Ojo con

- **Gasta cuota**: la primera corrida indexa el corpus (42 embeddings) en el volumen `volumen-verificacion-imagen`; IMG-5 ejecuta los 15 casos. Las corridas siguientes reutilizan el índice y solo pagan los casos.
- Necesita permiso sobre el daemon de Docker; sin él, IMG-1 falla con "permission denied" y las demás caen en cadena.
- Usa el puerto `8099` a propósito: si algo lo ocupa, IMG-2 falla aunque la imagen esté bien.
- Si el contenedor queda huérfano de una corrida anterior, `arrancar()` borra el que tenga su nombre antes de crear el nuevo.

Atte.-</br>
_Jorge Cárdenas Yañez_
