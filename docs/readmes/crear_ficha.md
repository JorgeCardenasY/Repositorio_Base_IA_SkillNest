# crear_ficha.py

**Ubicación:** [`crear_ficha.py`](../../crear_ficha.py)

## Qué hace

Escribe el esqueleto de `docs/ficha_diseno_funcional.md`: las cinco secciones y, en las tres primeras, una marca `[COMPLETAR: ...]` que dice qué va en cada espacio. Las secciones 4 y 5 quedan con `[PENDIENTE]` hasta el bloque siguiente.

## Uso

```bash
python crear_ficha.py
# Ficha creada en docs/ficha_diseno_funcional.md

python crear_ficha.py
# docs/ficha_diseno_funcional.md ya existe: no se sobrescribe para no perder tu trabajo.
# (código de salida 1)
```

## Qué hace por dentro

| Elemento | Qué hace |
|---|---|
| `RUTA` | `docs/ficha_diseno_funcional.md`, relativa: se ejecuta desde la raíz. |
| `ESQUELETO` | El texto completo de la plantilla, con las marcas por sección. |
| `main()` | Si el archivo existe, `SystemExit`; si no, crea `docs/` y escribe. |

## Ojo con

- **No sobrescribe, y eso es el punto.** Es la parte del script que se prueba: la segunda ejecución termina con código 1 y la ficha intacta. Un generador que borra trabajo hecho es peor que no tener generador.
- **Este repositorio ya tiene su ficha completa**, así que aquí el script no se ejecuta de verdad: hacerlo fallaría con razón. La creación y el rechazo se validaron en un directorio temporal.
- Crea `docs/` si no existe (`os.makedirs(..., exist_ok=True)`), pero no crea carpetas padre más arriba: se ejecuta desde la raíz.
- Las marcas `[COMPLETAR]` son las que `verificar_ficha.py` cuenta como error: mientras estén, la ficha no pasa.

Atte.-</br>
_Jorge Cárdenas Yañez_
