# verificar_gate3.py

**Ubicación:** [`verificar_gate3.py`](../../verificar_gate3.py)

## Qué hace

Reúne la evidencia del repositorio, la agrupa con `rubrica_gate3.py` y escribe el informe del Gate 3 con su puntaje, su nota y su veredicto. No repite ninguna comprobación: ejecuta los verificadores que ya existen y lee su recuento, así que la evidencia es la de siempre y no un puntaje que se pone uno mismo.

Modos: `--modo sin-docker` (por omisión) corre las fuentes rápidas y omite las que necesitan contenedores o gastan cuota; `--modo docker` las incluye y maneja la composición —baja todo al empezar, vuelve a levantar tras `frio` y tras `stack`, y deja todo apagado al terminar—. `--json` imprime el resultado legible por máquina en la salida estándar y manda las líneas de progreso a la de error.

El veredicto nunca es «APROBADO»: el §7.2 del ROADMAP deja el cuarto criterio no compensable pendiente de confirmación oficial y NC-3 lo confirma una persona en la defensa. Si todo cumple, el resultado es `PROVISIONAL` y el informe dice qué falta para cerrarlo.

## Uso

```bash
python verificar_gate3.py --modo sin-docker
python verificar_gate3.py --modo docker
python verificar_gate3.py --json > /tmp/gate3.json
```

Salida real (recortada), con los contenedores apagados y `docs/defensa.md` todavía sin escribir:

```
FALTA Presentación ejecutiva -> docs/defensa.md
1 de 5 entregables incompletos: el informe los anota y el resultado no puede cumplir
PASA  decisiones -> 7 de 7
PASA  demo -> 7 de 7
OMITE frio -> requiere docker
OMITE mitigaciones -> requiere cuota
PASA  ia -> 69 de 69
...
Puntaje: 99.2 de 100 (umbral 60); nota 6.9
Resultado: NO CUMPLE — faltan entregables: Presentación ejecutiva
Informe escrito en docs/gate3.md
```

## Qué hace por dentro

| Pieza | Qué hace |
| --- | --- |
| `FUENTES` | Cada fuente con su orden y su familia: `rapido`, `docker` o `cuota` |
| `leer_cifras()` | Convierte la salida de un verificador en `(cumplidas, total)`; en pytest cuenta `passed` frente a `passed + failed + error`, sin los omitidos |
| `primera_causa()` | La primera línea que explica un fallo, para que el puntaje no sea un número mudo |
| `puntuar()` | Cada criterio vale su peso por la media simple de sus fuentes disponibles |
| `estados_no_compensables()` | Distingue «cumple», «cumple con evidencia parcial», «sin comprobar en este modo» y «falla» |
| `decidir()` | Orden: entregables, no compensables, umbral y, si todo pasa, provisional |
| `informe()` | Las cinco secciones, más fecha, modo, huella y el motivo del veredicto |
| `correr_todas()` | Recorre las fuentes y, en modo docker, deja la composición en el estado que cada una necesita |

## Ojo con

- **Un entregable ausente no detiene la evaluación, pero impide cumplir.** El informe lo anota en su tabla y el veredicto es `NO CUMPLE` con el motivo; así se puede trabajar con el resto de la evidencia sin que el documento mienta.
- **Una fuente omitida no es una fuente rota.** Sin Docker, NC-1 queda «cumple con evidencia parcial» y NC-4 «sin comprobar en este modo»; solo una fuente que corrió y falló hace fallar un no compensable.
- **Los omitidos de pytest no cuentan como fallos:** son pruebas que no se pudieron correr sin clave, no pruebas que fallaron. Contarlos bajaría el criterio por una condición del entorno.
- **La media por fuente es simple:** cada fuente pesa lo mismo, tenga siete comprobaciones o doscientas. Un criterio sin ninguna fuente ejecutada vale cero, no se reparte.
- **La huella es de la evidencia, no del código:** dos corridas con los mismos recuentos dan la misma huella, aunque el repositorio haya cambiado de commit. Para saber sobre qué código se midió, el informe del registro de ejecución es el que lo dice.

Atte.-</br>
_Jorge Cárdenas Yañez_
