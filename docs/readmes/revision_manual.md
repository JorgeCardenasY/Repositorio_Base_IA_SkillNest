# revision_manual.py

**Ubicación:** [`src/revision_manual.py`](../../src/revision_manual.py)

## Qué hace

Contiene la revisión manual de la muestra de la métrica: 12 de las 22 respuestas de `src/resultados_metricas.json`, calificadas a mano con la rúbrica de tres preguntas —corrección factual, completitud y contradicción— y su nota explicativa. Al ejecutarlo, escribe `docs/revision_manual.json` con acentos y ñ intactos.

La muestra no es aleatoria y el archivo dice por qué: los 5 `f1` más bajos, los 5 más altos y 2 casos del medio (los horarios de check-in y check-out, datos que el hotel no publica), elegidos para comprobar si la métrica distingue un dato recuperado de uno inventado.

## Uso

```bash
python src/revision_manual.py
```

Salida real:

```
12 casos revisados en revision_manual.json
```

## Qué hace por dentro

| Pieza | Qué hace |
| --- | --- |
| `revision_manual` | La lista de los 12 casos con `consulta`, `f1`, las tres respuestas de la rúbrica y una `nota` que explica el juicio |
| `SALIDA` | `docs/revision_manual.json`, resuelto desde la raíz del repositorio |
| `main()` | Escribe el JSON con `indent=2` y `ensure_ascii=False` y dice cuántos casos guardó |

## Ojo con

- **Los `f1` son una foto del momento.** Si se vuelve a ejecutar `contar_coincidencias.py`, las respuestas cambian y la muestra debe revisarse de nuevo; el registro no se actualiza solo.
- **La nota es el dato que vale:** las tres respuestas de la rúbrica se leen de un vistazo, pero lo que permite discutir un caso es la explicación de por qué se marcó «no» o «sí». Un caso con `f1` alto y contradicción es el hallazgo más útil de la revisión.
- **No calcula nada:** no consulta al modelo ni recalcula métricas. Es el juicio humano escrito como dato, y por eso se puede versionar y citar.
- **La selección de los 2 casos del medio está razonada en la cabecera**, no es una elección arbitraria: los horarios son el ejemplo de dato operativo que sin recuperación el modelo no puede conocer.

Atte.-</br>
_Jorge Cárdenas Yañez_
