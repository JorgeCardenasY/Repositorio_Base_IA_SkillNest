# registrar_transferencia.py

**Ubicación:** [`registrar_transferencia.py`](../../registrar_transferencia.py)

## Qué hace

Escribe [`docs/prueba_transferencia.md`](../prueba_transferencia.md) a partir de [`transferencia.py`](transferencia.md): la fecha, el lector, la meta, la huella, la línea de método, la tabla de pasadas y la tabla de observaciones. Sin `--escribir` solo imprime el resumen por pantalla.

La huella son los doce primeros dígitos del SHA-256 de los datos: si alguien cambia una observación y no vuelve a escribir el registro, el verificador lo nota y nombra las dos huellas.

## Uso

```bash
python registrar_transferencia.py            # resumen, sin tocar archivos
python registrar_transferencia.py --escribir # escribe el registro
```

Salida real:

```
pasada 1: 1 min, 1 preguntas, no cumple
pasada 2: 1 min, 0 preguntas, cumple la meta
6 observaciones: 4 resueltas, 2 declaradas
registro escrito en docs/prueba_transferencia.md
```

## Qué hace por dentro

| Función | Qué hace |
| --- | --- |
| `huella()` | SHA-256 de lector, pasadas y observaciones, recortado a doce dígitos |
| `cumple()` | ¿Esa pasada llegó, en el tiempo y sin salir de los documentos? |
| `resumen()` | Una línea por pasada y otra con el reparto de estados |
| `escribir_registro()` | El Markdown completo, con las dos tablas |

## Ojo con

- **La huella no cubre `METODO` ni `META`**: una nota de cómo se hizo la prueba, o un cambio en la meta, no deben invalidar los datos ya anotados.
- **`--escribir` es lo único que toca el registro.** Ejecutar el script a secas es la forma de comprobar si el registro quedaría distinto.
- **Los textos de las observaciones van a una tabla**, así que no admiten una tubería: partiría la celda.
- **La fecha es la del día en que se ejecuta**, no la de la prueba: si se regenera otro día, cambia y la huella no.

Atte.-</br>
_Jorge Cárdenas Yañez_
