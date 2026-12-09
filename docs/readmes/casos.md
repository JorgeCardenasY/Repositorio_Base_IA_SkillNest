# casos.py

**Ubicación:** [`casos.py`](../../casos.py)

## Qué hace

Es la **tabla de casos de prueba** del servicio: una lista de diccionarios donde cada caso es una petición con su expectativa. Al ser datos y no código repetido, la misma tabla la usan las tres herramientas del repositorio: pytest (`tests/test_api.py`), el cliente HTTP (`cliente_externo.py`) y el generador de registros (`registrar_pruebas.py`).

## Uso

```python
from casos import CASOS, ejecutar_caso

for caso in CASOS:
    ok, estado, texto = ejecutar_caso(cliente, caso)
```

Los identificadores siguen una convención: `V-` son los válidos y `I-` los inválidos. Son 5 V- y 10 I-, quince en total.

## Qué hace por dentro

Cada caso declara:

| Clave | Qué significa |
| --- | --- |
| `id` | `V-01`… o `I-01`… |
| `descripcion` | Qué se está probando, en una frase |
| `metodo`, `ruta` | La petición |
| `json` | El cuerpo, cuando es JSON |
| `contenido` | El cuerpo crudo, para el caso que no es JSON válido |
| `estado` | El estado HTTP esperado |
| `contiene` | El fragmento que debe aparecer en la respuesta |

`ejecutar_caso(cliente, caso)` envía el caso con cualquier cliente que tenga `.request()` —el de pruebas de FastAPI o el de httpx2— y devuelve `(ok, estado, texto)`. Un caso se cumple si el estado coincide **y** el fragmento aparece en la respuesta.

## Qué recibe y qué devuelve

`ejecutar_caso` no lanza excepciones de validación: devuelve el estado obtenido para que cada herramienta decida cómo informarlo. Si hay `contenido`, envía `content=` con `Content-Type: application/json`; si no, `json=caso.get("json")`.

## Ojo con

- `contiene` **no** compara la respuesta completa: busca la señal del comportamiento (el horario `15:00`, `"fuentes":[]`, `no_encontrado`). Una frase entera rompería la prueba con el primer cambio de redacción.
- `LARGA = "a" * 600` existe para el caso del máximo: cambiarlo a 500 haría que el caso dejara de ser inválido.
- `V-02` espera `"fuentes":[]` con el JSON compacto de FastAPI, sin espacio después de los dos puntos. Si se cambia el serializador, el caso falla aunque la respuesta sea correcta.
- `I-07` espera 422 con el campo `nombre`: el nombre del documento se valida con un patrón de ruta, no en la lógica.
- La tabla no se ejecuta sola: es `verificar_cobertura` (`registrar_pruebas.py`) la que comprueba que sigue teniendo al menos 3 V-, 5 I- y los estados 404, 405 y 422.

Atte.-</br>
_Jorge Cárdenas Yañez_
