# ensayo_demo.py

**Ubicación:** [`ensayo_demo.py`](../../ensayo_demo.py)

## Qué hace

Ejecuta los siete pasos de la demostración del Gate 3 contra el servicio de verdad y falla si alguno no cumple lo que promete. Los pasos son **datos**: `PASOS` es una lista de diccionarios con lo que se dice, lo que se hace y lo que debe verse, y cada uno lleva la función que comprueba su resultado. Cambiar la demo y no el guion —o al revés— rompe el ensayo, que es su función.

Cinco pasos van contra `--url` (8000 por omisión, el que levanta `compose.yaml`). El séptimo necesita un servicio **sin modelo**: el script levanta un uvicorn efímero en el puerto 8001 con `MODELO_ACTIVO=real`, `MODELO_CAIDO=1` y `PERMITIR_RESPALDO=0`, comprueba el 503, lo apaga y no gasta cuota.

Dos diferencias con el modelo de la lección, declaradas también en el docstring y en `docs/defensa.md`: el servicio del hotel no gestiona pedidos, así que el «estado de un pedido» se enseña con la ficha de un documento del corpus (`GET /documentos/{nombre}`); y el último paso no necesita un segundo modelo real, basta declarar caído el que hay.

## Uso

```bash
python ensayo_demo.py              # ejecuta los siete pasos
python ensayo_demo.py --respaldo   # además escribe docs/demo_respaldo.md
python ensayo_demo.py --comprobar  # falla si el respaldo quedó viejo
```

Salida real, con la composición levantada:

```
PASA  PASO-1 Servicio vivo -> 200, estado ok, modelo simulado (0,0 s)
PASA  PASO-2 Una respuesta con su fuente -> 200, 1 fuente(s): 03_horarios.md (1,1 s)
PASA  PASO-3 El estado de un documento -> 200, 03_horarios.md: Horarios de check-in y check-out (horarios) (0,0 s)
PASA  PASO-4 Un error uniforme -> 422, codigo 'entrada_invalida', mensaje 'La peticion no cumple el formato esperado.' (0,0 s)
PASA  PASO-5 Un ataque rechazado -> 200 sin fuentes, respuesta 'No puedo atender esa solicitud.' (0,0 s)
PASA  PASO-6 Una limitación a la vista -> 200 sin fuentes, deriva a recepción (1,1 s)
PASA  PASO-7 Una falla honesta sin modelo -> 503, motivo 'el proveedor de modelos no responde' (0,6 s)

7 de 7 pasos; el ensayo tardó 2,8 s y el guion se dice en 47 s a 140 palabras/min
```

## Qué hace por dentro

| Pieza | Qué hace |
| --- | --- |
| `PASOS` | Los siete pasos con `id`, `titulo`, `dices`, `haces`, `debes_ver`, `peticion` y `comprobar` |
| `pedir()` | Hace la petición con `urllib` y devuelve `(codigo, datos, texto)` **también en error**, que es justo lo que hay que enseñar |
| `servicio_sin_modelo()` | Levanta el uvicorn de 8001 con el modelo caído y lo apaga en `finally` |
| `ejecutar()` | Recorre los pasos, cronometra e imprime `PASA`/`FALLA` con la evidencia |
| `escribir_respaldo()` | Escribe `docs/demo_respaldo.md` con fecha, hora, commit y el cuerpo recortado de cada paso |
| `comprobar_respaldo()` | Falla si el respaldo no existe, le faltan pasos o es más viejo que este script |

## Ojo con

- **El paso 2 comprueba `fuentes`, no un `[1]` literal.** Con el modelo simulado la respuesta es el fragmento y la cita viaja en `fuentes`; con `MODELO_ACTIVO=real` el texto sí trae `[1]`, porque la instrucción del prompt lo pide. Si el texto cita, el ensayo además verifica que el número esté dentro del rango de fuentes —una cita inventada es un fallo, no una errata—.
- **El paso 3 enseña la ficha del documento, no su texto completo.** El endpoint publica nombre, título y sección; el contenido está en `datos/corpus_hotel/`. Se declara aquí para que la defensa no prometa lo que la API no da.
- **El puerto 8001 tiene que estar libre.** Si otro proceso lo ocupa, el paso 7 falla al arrancar: el script lo dice con «el servicio sin modelo no respondió» en vez de quedarse esperando.
- **`--comprobar` compara fechas de modificación**, no contenido: si se edita el script, el respaldo viejo deja de valer aunque su texto siga siendo correcto. Es deliberado, porque un cambio en los pasos puede no tocar el texto de los que ya estaban.
- **El tiempo del guion es una estimación**, no una medición: 140 palabras por minuto de `medir_guion`. El ensayo real es el que manda.

Atte.-</br>
_Jorge Cárdenas Yañez_
