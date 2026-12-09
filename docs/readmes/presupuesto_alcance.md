# presupuesto_alcance.py

**Ubicación:** [`presupuesto_alcance.py`](../../presupuesto_alcance.py)

## Qué hace

Reparte las horas que quedan del módulo entre las funcionalidades que el Hotel Amaru quiere, y dice en voz alta qué queda fuera y por qué. No estima: decide con las cuatro reglas de la lección puestas en el código.

## Uso

```bash
python presupuesto_alcance.py              # 20 h disponibles
python presupuesto_alcance.py --horas 16   # otro escenario, para ver qué se cae
```

Salida real de este repositorio:

```
Pedido: 52.5 h | Presupuesto: 10.0 h (5.2 veces lo disponible)

DENTRO DEL MVP (10.0 h):
  RNF-01 Latencia y costo medidos por etapa de la consulta [api, 1.0 h]
  RNF-02 Evaluacion de la recuperacion con precision y recall [rag, 1.0 h]
  RF-02 Respuestas citadas desde el indice persistido del corpus [rag, 2.0 h]
  RF-01 Endpoint de consulta con respuesta y fuentes [api, 3.0 h]
  RNF-03 Servicio empaquetado que levanta con un comando [contenedor, 3.0 h]

FUERA DE ALCANCE:
  RF-07 Integracion con el PMS real del hotel -> requiere datos o sistemas reales
  RF-06 Derivacion a recepcion para huespedes con reserva -> no cabe en el presupuesto
  RF-05 Respuestas en español e ingles -> no cabe en el presupuesto
  RF-08 Panel web de metricas con graficos -> no cabe en el presupuesto

Las tres capas obligatorias estan cubiertas.
```

## Qué hace por dentro

| Elemento | Qué hace |
|---|---|
| `HORAS_DISPONIBLES` | 20 h: el total del módulo. |
| `RESERVA_PRUEBAS_DOCS` | 0,30: reserva para pruebas, documentación y ensayo. |
| `MARGEN_IMPRESOS` | 0,20: margen para imprevistos, que **no** se planifica. |
| `FACTOR_NOVEDAD` | 1,5: lo que usa tecnología nueva cuesta una vez y media. |
| `CAPAS_OBLIGATORIAS` | `{api, rag, contenedor}`: sin las tres no hay entrega. |
| `horas_reales(f)` | Horas ideales corregidas por novedad. |
| `presupuesto(horas)` | `total × (1 − 0,30 − 0,20)`: lo que de verdad se reparte. |
| `recortar(fs)` | Ordena imprescindibles por costo, descarta lo que necesita sistemas reales y corta al llegar al límite. |
| `capas_faltantes(dentro)` | Capas obligatorias que el MVP no cubre. |
| `informe(...)` | Imprime el reparto y devuelve las horas comprometidas. |

## Ojo con

- **Los ids son los de `docs/ficha_diseno_funcional.md`.** La revisión del alcance detectó que el script numeraba distinto que la ficha y se alinearon: RF-05 son los idiomas, RF-07 el PMS, RF-08 el panel.
- **La línea `Presupuesto: 10.0 h` no es un adorno**: es la suma de construcción que el plan por hitos de la ficha respeta (H1 a H4 suman 10 h). Si cambia aquí, cambia allí.
- **`sistema_real` se evalúa antes que el presupuesto**: el PMS del hotel queda fuera aunque sobraran horas, porque no hay datos ni accesos.
- Los nombres de las funcionalidades van sin tildes a propósito: el informe se lee en consolas donde la codificación no siempre acompaña.

Atte.-</br>
_Jorge Cárdenas Yañez_
