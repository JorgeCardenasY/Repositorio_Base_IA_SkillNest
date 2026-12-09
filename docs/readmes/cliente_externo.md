# cliente_externo.py

**Ubicación:** [`cliente_externo.py`](../../cliente_externo.py)

## Qué hace

Ejecuta la tabla de `casos.py` contra el servicio **en marcha**, por HTTP real con httpx2, y termina con código 0 o 1. Es la diferencia con `verificar_servicio.py`, que llama a la aplicación sin servidor: este script comprueba lo que vería cualquier cliente, incluido el enrutado y los códigos tal como salen de uvicorn.

## Uso

```bash
# Servicio en otra terminal
uvicorn servicio.main:app --reload

# Con el puerto por defecto (8000)
python cliente_externo.py

# Con otro puerto
python cliente_externo.py http://127.0.0.1:8001
```

Salida esperada, una línea por caso y un total:

```
PASA  V-01 POST /consulta -> esperado 200, obtenido 200
...
PASA  I-10 GET /ruta-inexistente -> esperado 404, obtenido 404

15 de 15 casos cumplidos
```

## Qué hace por dentro

1.- Hace un **health check** previo a `/salud` con un cliente de 5 s de espera; si no responde 200, lo dice y devuelve `False` sin lanzar quince errores de conexión.</br>
2.- Abre un segundo cliente de 10 s de espera y recorre `CASOS` con `ejecutar_caso`.</br>
3.- Imprime veredicto, id, método, ruta, estado esperado y estado obtenido.</br>
4.- Termina con 0 si todos pasan y 1 si alguno falla, para poder usarlo en una verificación automática.</br>
5.- Si el servicio no está arrancado, `httpx2.ConnectError` se captura y se imprime `No se pudo conectar a <url>. Arranca el servicio.` en vez de un traceback.</br>

## Qué recibe y qué devuelve

`main(base_url)` recorre la tabla y devuelve un booleano. El bloque `__main__` traduce ese booleano (y la falta de conexión) a un código de salida.

## Ojo con

- Ejecútalo **desde la raíz**: importa `casos`, y desde otra carpeta aparece `ModuleNotFoundError: No module named 'casos'`.
- `V-01` y `V-02` pasan por la lógica real: la primera gasta una generación, la segunda solo un embedding (el umbral la corta antes de generar).
- Un caso que falla no detiene la tanda: se informa y se sigue, para ver todos los problemas de una vez.
- El health check usa `/salud`, que no toca el índice ni el modelo: sirve para saber si el proceso está vivo, no si Gemini responde.
- Si el puerto está ocupado, uvicorn arranca en otro y el script apunta al equivocado: pasa la dirección como argumento.

Atte.-</br>
_Jorge Cárdenas Yañez_
