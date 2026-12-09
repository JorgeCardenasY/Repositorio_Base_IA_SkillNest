# pipeline_texto.py

**Ubicación:** [`src/pipeline_texto.py`](../../src/pipeline_texto.py)

## Qué hace

Compara una referencia con una respuesta de ejemplo y muestra cuánta coincidencia gana el texto al procesarlo: palabras crudas frente a tokens normalizados. Es la demostración de por qué el pipeline de limpieza importa antes de medir similitud —mayúsculas, puntuación y palabras vacías inflan o desinflan el porcentaje—.

El `__main__` solo calcula, sin consultar al modelo, para que la salida sea reproducible. `consultar_texto()` queda disponible para obtener respuestas reales: importa `cliente.consultar_modelo` **dentro de la función**, así importar este módulo no carga el `.env` ni `requests` ni gasta cuota.

## Uso

```bash
python src/pipeline_texto.py
```

Salida real:

```
[Caso 1] Coincidencia texto crudo: 77.8%
[Caso 1] Coincidencia texto procesado: 88.9%
```

## Qué hace por dentro

| Pieza | Qué hace |
| --- | --- |
| `consultar_texto()` | Devuelve el texto del modelo para una pregunta; el import del cliente vive dentro de la función |
| Bloque `__main__` | Toma dos frases fijas, calcula la intersección de palabras y de tokens procesados y muestra los dos porcentajes |

## Ojo con

- **El tanto por ciento se calcula sobre la referencia**, no sobre la respuesta: es una cobertura de la referencia, no una precisión. La métrica que se publica para el corpus es la de `contar_coincidencias.py`, que separa precisión y cobertura.
- **El `__main__` no es una prueba:** compara dos frases escritas en el archivo y **siempre** da lo mismo, aunque el pipeline cambie de comportamiento en otros textos. La prueba del pipeline está en `tests/parciales/`.
- **Hay un bloque de comentario con un caso alternativo** («Python es un de programación…») que se cambia a mano para ver otra comparación; no se ejecuta.
- **El docstring de la cabecera conserva una corrida vieja** (57,1 % y 100,0 %): es de antes de cambiar el texto del caso. La salida de arriba es la de hoy; si se vuelve a cambiar el par de frases, cambia otra vez.
- **`consultar_texto()` sí gasta cuota** y no se usa en el bloque principal: la ficha lo separa para que nadie lo confunda con un cálculo local.

Atte.-</br>
_Jorge Cárdenas Yañez_
