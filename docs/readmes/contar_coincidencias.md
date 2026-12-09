# contar_coincidencias.py

**Ubicación:** [`src/contar_coincidencias.py`](../../src/contar_coincidencias.py)

## Qué hace

Mide la calidad de las respuestas del chatbot comparando los tokens de una referencia con los de la respuesta: precisión (cuánto de lo dicho está en la referencia), cobertura (cuánto de la referencia se dijo) y F1 (su media armónica). Procesa los dos textos con `pipeline.procesar_texto` antes de contar, y cuenta las repeticiones con `Counter`, no con conjuntos: una palabra repetida tres veces cuenta tres.

El bloque `__main__` recorre el dataset de evaluación, consulta al modelo una vez por caso y guarda `src/resultados_metricas.json` **tras cada caso**, para no perder la corrida si el proveedor corta por cuota. Importar el módulo no consulta al modelo ni escribe archivos.

## Uso

El cálculo, sin gastar cuota:

```python
from contar_coincidencias import calcular_metricas

calcular_metricas(
    "Python fue creado en 1991 por Guido van Rossum.",
    "Python fue creado en 1989 por Guido van Rossum, pensado como sucesor de ABC.",
)
```

Salida real:

```
{'precision': 0.5714285714285714, 'cobertura': 0.8888888888888888, 'f1': 0.6956521739130435}
```

La corrida completa:

```bash
python src/contar_coincidencias.py
```

Gasta 22 llamadas al modelo (una por caso, con 3 segundos de pausa) y termina con `N casos guardados en resultados_metricas.json`, el `f1` promedio y los tres peores casos; si guardó menos de 20, sale con error.

## Qué hace por dentro

| Pieza | Qué hace |
| --- | --- |
| `contar_coincidencias()` | Suma el mínimo de cada token entre las dos listas: respeta las repeticiones |
| `calcular_precision_cobertura_f1()` | Las tres métricas de dos listas de tokens; devuelve ceros si alguna lista está vacía |
| `calcular_metricas()` | Procesa los dos textos y delega en la anterior: es la puerta que usan el `__main__` y las pruebas |
| `generar_resultados()` | Consulta el modelo por caso, mide y escribe el JSON tras cada uno |
| `resumir_metricas()` | Media de `f1` y número de casos |
| `main()` | Ejecuta todo y falla si se guardaron menos de 20 casos |

## Ojo con

- **El `f1` premia la coincidencia de palabras, no la verdad.** Una respuesta que repite los términos de la referencia pero invierte el sentido obtiene una nota alta; por eso existe `revision_manual.py`, que califica 12 respuestas a mano y encontró contradicciones donde la métrica veía coincidencia.
- **Precisión y cobertura se calculan sobre tokens procesados**, así que el pipeline (minúsculas, sin puntuación, sin palabras vacías) cambia el resultado. Cambiar `pipeline.py` invalida las comparaciones con corridas anteriores.
- **Los horarios de check-in y check-out están en el dataset a propósito:** son datos operativos que el hotel no publica, así que sin recuperación el modelo no puede acertarlos y la métrica debe reflejarlo.
- **La escritura por caso es una decisión de coste:** una corrida de 22 llamadas puede cortarse por cuota, y perder 21 resultados por el fallo del último sería peor que un JSON a medio escribir.
- **El JSON es una foto con fecha:** si se rehace la corrida, `revision_manual.py` debe revisarse otra vez, porque los `f1` de su muestra dejan de corresponder.

Atte.-</br>
_Jorge Cárdenas Yañez_
