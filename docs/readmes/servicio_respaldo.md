# servicio/respaldo.py

**Ubicación:** [`servicio/respaldo.py`](../../servicio/respaldo.py)

## Qué hace

Elige qué modelo atiende la consulta y deja explícito el camino del respaldo. En esta solución el cliente real de Gemini está integrado y probado desde el Módulo 2, así que la pieza incompleta no es el cliente sino su **disponibilidad**: sin clave, con la cuota agotada o con el proveedor caído, el modelo real no puede responder.

`elegir_modelo()` recorre cuatro decisiones: sin pedir el real atiende el simulado; si se pide el real y está disponible, atiende el real; si se pide el real y no está, entra el respaldo **solo con `PERMITIR_RESPALDO=1`**; en cualquier otro caso lanza `ModeloNoDisponible` con el motivo. No hay un quinto camino por el que el respaldo se active solo.

Las cinco reglas del respaldo se cumplen aquí: mismo contrato (`ModeloRespaldo` hereda de `ModeloSimulado`), activación a propósito, visibilidad en `/salud` con `modelo_activo`, condición de retiro escrita en `docs/respaldos.md` y declaración en el registro de ejecución, que le pregunta a la API qué modelo atiende.

## Uso

```python
from servicio import config, respaldo

print(config.modelo_pedido(), config.respaldo_permitido())
print(respaldo.elegir_modelo().nombre)
print(respaldo.ModeloSimulado().generar("A que hora es el check-in?")[:70])
```

Salida real con `MODELO` sin definir y sin permiso de respaldo:

```
simulado False
simulado
No encuentro esa informacion en el manual del hotel. Consulta en recepc
```

`ModeloReal().motivo_no_disponible()` devuelve `"falta GEMINI_API_KEY"` sin clave y `None` cuando el modelo puede usarse; nunca imprime la clave.

## Qué hace por dentro

| Pieza | Qué hace |
| --- | --- |
| `ModeloReal` | El chat de Gemini; construye el cliente la primera vez que se usa y falla con `ModeloNoDisponible` si falta clave o proveedor |
| `ModeloRespaldo` | El doble simulado con otro nombre: mismo contrato, así que sustituirlo no rompe al siguiente componente |
| `elegir_modelo()` | Devuelve el modelo que atiende ahora o falla a la vista; es el único sitio donde se decide |

## Ojo con

- **`ModeloNoDisponible` se importa de `cadena.py` y se reexporta aquí.** Nació en la cadena porque también la necesita `recuperar`; quien la importaba de `respaldo` sigue funcionando, y `errores.py` la engancha al 503 en un solo sitio.
- **El respaldo no es un modo por defecto.** Sin `PERMITIR_RESPALDO=1` la API responde 503 en vez de contestar con el doble: un respaldo invisible es peor que un fallo visible.
- **El nombre del modelo es lo que se publica.** `/salud` y el registro de ejecución leen `modelo_activo`; declarar «real» lo simulado convertiría el registro en una afirmación falsa.
- **`generar()` de la cadena no usa este módulo:** sin modelo explícito usa el simulado a propósito, para que ninguna prueba llame a Gemini por descuido. La pieza real se pide aquí y se pasa.

Atte.-</br>
_Jorge Cárdenas Yañez_
