# servicio/contratos.py

**Ubicación:** [`servicio/contratos.py`](../../servicio/contratos.py)

## Qué hace

Escribe como código el contrato entre los componentes de la cadena: el recuperador promete una lista de fragmentos con exactamente `fuente` y `texto`, y el modelo promete un texto. `exigir()` comprueba esa forma en las fronteras de `cadena.ejecutar` y, si no se cumple, detiene la cadena **nombrando al culpable** —el componente y el campo— en vez de dejar que el error aparezca cinco llamadas más abajo.

La pieza que más se usa es `Fragmento`, con `extra="forbid"`: un campo sobrante es un error, así que un renombre se lee completo en un renglón —falta `texto` y sobra `contenido`— y no se convierte en un fragmento silenciosamente incompleto.

## Uso

```python
from servicio import contratos

contratos.exigir(
    list[contratos.Fragmento],
    [{"fuente": "carta_2024.md", "contenido": "El desayuno cuesta 12000."}],
    "recuperar",
)
```

Salida real:

```
recuperar no cumple su contrato: 0.texto: Field required; 0.contenido: Extra inputs are not permitted
```

## Qué hace por dentro

| Pieza | Qué hace |
| --- | --- |
| `Fragmento` | El contrato del recuperador: `fuente` y `texto` obligatorios; `titulo` y `seccion` opcionales, para la cita; ningún campo más |
| `ContratoIncumplido` | La excepción que señala un componente que entregó algo distinto de lo prometido |
| `exigir(tipo, valor, componente)` | Valida con `TypeAdapter` y, si falla, arma el mensaje con la ubicación y la descripción de cada problema |

## Ojo con

- **El mensaje no repite el valor recibido.** Solo lleva la ubicación (`0.texto`) y la descripción (`Field required`). Ese valor puede ser una pregunta de un huésped o un secreto, y el registro del servidor no es lugar para ninguno de los dos.
- **`titulo` y `seccion` son opcionales, no sobrantes.** Un índice anterior a la unidad 2.5 no los traía, y exigirlos habría dejado el servicio sin arrancar contra un índice viejo. Con `extra="forbid"` siguen sin colarse campos que nadie declaró.
- **`extra="forbid"` es deliberado:** sin él, un `contenido` renombrado pasaría la validación como campo ignorado y el prompt se armaría sin texto, con el fallo lejos de su causa.
- **Valida forma, no verdad:** que el fragmento sea un fragmento no dice que sea el fragmento correcto. Eso lo miden `evaluacion_recuperacion.py` y la matriz de pruebas.
- **Requiere Pydantic 2** (`TypeAdapter`, `ConfigDict`), que el proyecto fija en `requirements.txt`; con Pydantic 1 este módulo no importa.

Atte.-</br>
_Jorge Cárdenas Yañez_
