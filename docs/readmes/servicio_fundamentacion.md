# servicio/fundamentacion.py

**Ubicación:** [`servicio/fundamentacion.py`](../../servicio/fundamentacion.py)

## Qué hace

Comprueba que una respuesta se apoye en los fragmentos recuperados con tres reglas mecánicas: sin fragmentos y sin el texto de «no encuentro», la respuesta se inventó; una cifra que no está en el apoyo es una cifra inventada; un documento nombrado que no se recuperó es una fuente inventada.

No importa nada de la cadena, y eso es a propósito: se prueba sola y `cadena.ejecutar` la llama sin crear una dependencia circular. Devuelve una lista de `(codigo, detalle)` —vacía si todo cuadra— y la cadena decide qué hacer: hoy, sustituir la respuesta por el texto de «no encuentro» y anotar el código en el registro.

## Uso

```python
from servicio.fundamentacion import problemas_de_respaldo

apoyo = [{"texto": "El desayuno cuesta 12000 pesos.", "fuente": "carta_2024.md"}]
problemas_de_respaldo("El desayuno cuesta 12000 y esta en carta_2024.md.", apoyo, "No encuentro ese dato.")
problemas_de_respaldo("El desayuno cuesta 15000 y esta en carta_2025.md.", apoyo, "No encuentro ese dato.")
```

Salida real:

```
[]
[('cifra_inventada', '15000 no esta en el apoyo'), ('fuente_inventada', 'carta_2025.md no se recupero')]
```

## Qué hace por dentro

| Pieza | Qué hace |
| --- | --- |
| `problemas_de_respaldo()` | Aplica las tres reglas y devuelve `(codigo, detalle)` por cada problema; la lista vacía si la respuesta se sostiene |
| `CIFRAS` | Encuentra los números escritos en dígitos, tanto en la respuesta como en el apoyo |
| `DOCUMENTOS` | Reconoce nombres de archivo con extensión `pdf`, `docx`, `doc`, `txt` o `md` |

## Ojo con

- **Lo que ve y lo que no está escrito como prueba:** ve cifras en dígitos, nombres de documento y respuestas sin ningún fragmento; **no ve** una afirmación agregada sin cifras ni una cifra escrita con letras («doce mil pesos»). El límite está en `tests/parciales/`, no escondido en un comentario.
- **Primero se quitan los nombres de documento y luego se buscan cifras.** El año de `ubicacion_2024.md` no es un dato inventado, y contarlo dos veces daría dos problemas donde hay uno.
- **El detalle sí nombra la cifra y el documento**, a diferencia del contrato: aquí el dato ya está en la respuesta que se le mostró al usuario, y quien revisa el fallo necesita saber qué se descartó.
- **Es una guardia, no una verificación semántica:** una respuesta que repite el apoyo palabra por palabra pero invierte su sentido pasa estas reglas. Por eso la matriz de pruebas incluye casos de contradicción, que esta función no detecta.

Atte.-</br>
_Jorge Cárdenas Yañez_
