# enrutamiento.py

**Ubicación:** [`src/enrutamiento.py`](../../src/enrutamiento.py)

## Qué hace

Muestra el patrón de enrutamiento de LangChain: clasifica el mensaje en una palabra —`pregunta`, `queja` o `sugerencia`— y lo manda por una de tres cadenas distintas. Se compone con `RunnablePassthrough.assign` para añadir la clasificación al estado y `RunnableBranch` para elegir la rama; la última condición es la que atiende por defecto.

Además del camino feliz, el módulo resuelve lo que la práctica suele dejar fuera: el *fallback*. `cadena_robusta` envuelve la cadena con `with_fallbacks([respuesta_generica], exception_key="error")`, así que una caída del modelo —cuota, 401, conexión— termina en una respuesta genérica y una línea de `error.log`, no en una excepción que llegue al usuario.

## Uso

```bash
python src/enrutamiento.py
```

Con clave, responde a un mensaje real y gasta cuota. Sin clave se puede probar el enrutamiento sin llamar al modelo, inyectando las tres ramas:

```python
from src.enrutamiento import construir_bifurcacion

rama = construir_bifurcacion(
    queja=lambda x: "QUEJA",
    sugerencia=lambda x: "SUGERENCIA",
    defecto=lambda x: "PREGUNTA",
)
rama.invoke({"mensaje": "hola", "clasificacion": "sugerencia"})
```

Salida real con las tres ramas inyectadas:

```
queja -> QUEJA
sugerencia -> SUGERENCIA
otra -> PREGUNTA
```

## Qué hace por dentro

| Pieza | Qué hace |
| --- | --- |
| `construir_paso_clasificacion()` | Plantilla + modelo + `StrOutputParser` + normalización; recibe el modelo para poder inyectar uno falso |
| `construir_bifurcacion()` | Arma el `RunnableBranch` con las tres ramas; las tres se pueden sustituir |
| `construir_cadena_con_enrutamiento()` | `RunnablePassthrough.assign(clasificacion=...)` seguido de la bifurcación |
| `respuesta_generica` | El `RunnableLambda` del *fallback*, que además deja el error en `error.log` |
| `procesar_mensaje_seguro()` | Última red: captura cualquier excepción y devuelve un texto para el usuario |

## Ojo con

- **El *fallback* se registra en `error.log`**, no en la salida: sin ese archivo, una caída del modelo se ve como una respuesta amable y nadie se entera de que algo falló.
- **`logging.basicConfig(..., force=True)`** reconfigura el logger raíz al importar el módulo, lo que afecta a cualquier biblioteca que ya hubiera configurado el suyo. En este repositorio no compite con nadie; en una aplicación grande habría que moverlo a un arranque explícito.
- **La clasificación se normaliza con `strip().lower()`** porque el modelo devuelve la etiqueta con espacios o mayúsculas; sin eso, `"Queja "` no entra por la rama de queja y cae en la de pregunta.
- **Es una pieza didáctica de U2.6**, no el enrutador del servicio: el asistente del hotel tiene una sola ruta y su defensa está en `servicio/cadena.py`.

Atte.-</br>
_Jorge Cárdenas Yañez_
