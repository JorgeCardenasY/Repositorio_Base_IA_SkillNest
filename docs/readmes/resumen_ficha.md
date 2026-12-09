# resumen_ficha.py

**Ubicación:** [`resumen_ficha.py`](../../resumen_ficha.py)

## Qué hace

Imprime los hechos objetivos que el revisor necesita **antes** de opinar: cuántos requerimientos hay, qué imprescindibles y RNF se quedaron sin criterio, cuántas horas suman los hitos contra el tope, y qué criterios o hitos quedaron sueltos. No juzga ni aprueba.

## Uso

```bash
python resumen_ficha.py
```

Salida real de este repositorio:

```
RF: 8 | RNF: 3
Alcance: imprescindibles 4, deseables 2, fuera de alcance 2
Criterios de aceptacion: 7
Imprescindibles y RNF sin criterio: ninguno
Hitos: 6 | Horas planificadas: 16.0 h de 16.0 h posibles (20.0 h menos 4.0 h de margen)
Criterios que ningun hito comprueba: ninguno
Hitos sin criterio: ninguno
```

## Qué hace por dentro

| Función | Qué hace |
|---|---|
| `lista(elementos)` | Une la lista o devuelve `ninguno`. |
| `resumen(ficha)` | Imprime las siete líneas y devuelve los conteos (`rf`, `rnf`, `criterios`, `hitos`, `horas`, `sin_criterio`) para reutilizarlos. |
| `main()` | Falla con un mensaje claro si la ficha no existe, y llama a `resumen(cargar())`. |

## Ojo con

- **El tope es `disponibles − margen`**, no `disponibles`: el margen de imprevistos no se planifica. Aquí 20 − 4 = 16, y los hitos suman 16 exactas, así que el margen queda intacto.
- **"Imprescindibles y RNF sin criterio" es la lista que más cambia una ficha**: cada elemento que aparece ahí es un requerimiento que nadie podrá dar por terminado.
- Los conteos se obtienen de `ficha_datos.cargar()`, así que si una línea de la ficha no respeta el formato, el resumen la cuenta como ausente. Es la señal de que hay que arreglar la línea, no el script.

Atte.-</br>
_Jorge Cárdenas Yañez_
