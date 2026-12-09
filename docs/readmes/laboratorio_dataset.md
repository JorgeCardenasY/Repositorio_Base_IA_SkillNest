# laboratorio_dataset.py

**Ubicación:** [`src/laboratorio_dataset.py`](../../src/laboratorio_dataset.py)

## Qué hace

Prepara un dataset de afinado fino para clasificar errores técnicos en una de cinco categorías (`red`, `autenticacion`, `cuota`, `entorno`, `consistencia_indice`) con una acción sugerida, y trae las dos guardias que el ejercicio pide antes de gastar dinero en el *tuning*: validar la forma de cada ejemplo y mirar el balance de categorías.

El `__main__` es el camino caro: crea un `genai.Client` contra Vertex AI, apunta a un dataset en Cloud Storage y lanza un `tune` con modo PEFT y adaptador de tamaño 4. No forma parte de la entrega del asistente y no se ejecuta en ninguna verificación.

## Uso

Sin lanzar el *tuning*, las dos funciones locales se usan así:

```python
import laboratorio_dataset as lab

lab.validar_dataset(lab.examples)
lab.chequear_balance(lab.ejemplos_raw)
```

Salida real:

```
[]
Counter({'entorno': 3, 'autenticacion': 2, 'red': 1, 'cuota': 1, 'consistencia_indice': 1})
```

## Qué hace por dentro

| Pieza | Qué hace |
| --- | --- |
| `ejemplos_raw` y `examples` | Los ocho ejemplos de error con su categoría y su acción, y su conversión a `TuningExample` con `text_input` y `output` en JSON |
| `validar_dataset()` | Devuelve la lista de problemas: `text_input` vacío, `output` vacío o no JSON, ejemplo duplicado o falta de alguna clave esperada |
| `chequear_balance()` | Cuenta los ejemplos por categoría con `Counter` |
| `esperar_a_que_termine()` | Consulta el trabajo cada 30 segundos hasta un estado final (terminado, fallido, cancelado o parcialmente terminado) |

## Ojo con

- **El dataset está desbalanceado y la función lo dice:** `entorno` triplica a `red`, `cuota` y `consistencia_indice`. Es exactamente el riesgo «Dataset de tuning desbalanceado» de `src/matriz_riesgos.py`, y el motivo de que el balance se mire antes de entrenar en vez de después.
- **`__main__` gasta dinero y escribe en un proyecto de Google Cloud** (`project-87ac4e31-…`, `gs://bucket_first_ai/…`). No se ejecuta en la puerta de verificación ni en las pruebas.
- **Las credenciales se resuelven por entorno**, no por argumento: sin `GOOGLE_APPLICATION_CREDENTIALS` y un bucket propio, el bloque principal falla en el cliente o en el `tune`, y el `try` lo imprime como error en vez de propagarlo.
- **`validar_dataset()` no comprueba que la categoría sea una de las cinco:** valida forma y claves, no semántica. Un ejemplo con `categoria: "otra"` pasaría la validación.

Atte.-</br>
_Jorge Cárdenas Yañez_
