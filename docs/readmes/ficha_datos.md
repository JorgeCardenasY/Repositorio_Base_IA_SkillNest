# ficha_datos.py

**Ubicación:** [`ficha_datos.py`](../../ficha_datos.py)

## Qué hace

Convierte la ficha en un diccionario de Python: requerimientos, cajones del alcance, criterios de aceptación e hitos, cada uno con sus referencias cruzadas ya extraídas. No imprime nada y no decide nada; es la capa de lectura que usan `resumen_ficha.py` y `verificar_ficha_completa.py`.

## Uso

```bash
python -c "from ficha_datos import cargar; print(cargar()['cajones'])"
# {'Imprescindible': ['RF-01', 'RF-02', 'RF-03', 'RF-04'],
#  'Deseable': ['RF-05', 'RF-06'],
#  'Fuera de alcance': ['RF-07', 'RF-08']}
```

## Qué devuelve `cargar()`

| Clave | Contenido |
|---|---|
| `rf`, `rnf` | `{id: texto}` de las secciones de requerimientos. |
| `cajones` | `{Imprescindible/Deseable/Fuera de alcance: [ids]}`. |
| `criterios` | `[{id, cubre: [ids], texto}]`. |
| `hitos` | `[{id, horas, cubre: [ids], criterios: [ids]}]`. |
| `disponibles`, `margen` | Las horas del plan, o `None` si las líneas no están. |
| `texto4`, `texto5` | El texto crudo de las secciones 4 y 5, para contar líneas y buscar marcas. |

## Los dos patrones reconstruidos

La transcripción de la lección llegó con dos expresiones dañadas. Aquí se reconstruyeron por el formato que la propia ficha define:

```python
PATRON_CA   = r"(?m)^- (CA-\d{2}) \(([^)]*)\): (.+)$"
PATRON_HITO = rf"(?m)^- (H\d+) \({NUMERO} h\): (.+)$"
```

Copiarlas tal como venían (`(CA-\d{2}) [)]*): ` y `(H\d+) NUMEROh: `) habría devuelto cero criterios y cero hitos con la ficha bien escrita: el verificador diría "la seccion 4 no tiene criterios" sin que el problema estuviera en la ficha.

## Ojo con

- **Reutiliza `leer_secciones` de `verificar_ficha.py`**, y de paso deja `RUTA` en su propio espacio de nombres: por eso `resumen_ficha.py` puede hacer `from ficha_datos import RUTA, cargar`.
- **Una línea mal escrita no da error, desaparece.** Si un criterio no sigue el formato, simplemente no aparece en `cargar()`, y quien lo detecta es el conteo de `verificar_ficha_completa.py` (`^- CA` contra criterios leídos).
- El signo de la derecha admite coma decimal (`2,5 h`) además de punto, porque la ficha se escribe en español.

Atte.-</br>
_Jorge Cárdenas Yañez_
