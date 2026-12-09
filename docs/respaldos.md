# Componentes de respaldo

| Pieza incompleta | Respaldo | Mismo contrato | Cómo se activa | Cómo se ve | Condición de retiro |
|---|---|---|---|---|---|
| Modelo real (Gemini), cuando falta la clave, se agota la cuota o el proveedor está caído | `ModeloRespaldo` en `servicio/respaldo.py`, que hereda de `ModeloSimulado` | `generar(prompt)` devuelve un texto; sin contexto responde `SIN_INFORMACION`; publica `nombre` | `MODELO_ACTIVO=real` y `PERMITIR_RESPALDO=1` | `/salud` muestra `modelo_activo: respaldo`, y el registro de ejecución lo repite | que la clave esté presente y `MODELO_ACTIVO=real` dé `modelo_activo: real` con los escenarios en 14 de 14 |

En esta solución el cliente real de Gemini **está integrado y probado** desde el
Módulo 2: la pieza incompleta no es el cliente sino su disponibilidad. Por eso
`CLIENTE_INTEGRADO` no existe como interruptor y el respaldo cubre el caso real
de la clave ausente, la cuota agotada o el proveedor caído.

## Por qué el respaldo no se activa solo

`elegir_modelo()` tiene cuatro salidas y ninguna improvisa:

| Se pide | El modelo real… | Resultado |
|---|---|---|
| `MODELO_ACTIVO=simulado` (por omisión) | no se consulta | `ModeloSimulado` |
| `MODELO_ACTIVO=real` | está disponible | `ModeloReal` |
| `MODELO_ACTIVO=real` y `PERMITIR_RESPALDO=1` | no está disponible | `ModeloRespaldo`, y `/salud` lo declara |
| `MODELO_ACTIVO=real` sin permiso | no está disponible | `ModeloNoDisponible`: la API responde 503 `modelo_no_disponible` |

Una versión anterior de este proyecto usaba el doble **automáticamente** cuando
faltaba la clave. Se retiró en U3.4-08: convertía un fallo visible en una
respuesta que nadie sabía de dónde salía. Ahora, sin permiso, la API falla a la
vista.

## Reglas de este proyecto

- El respaldo nunca se activa solo: sin `PERMITIR_RESPALDO=1`, un modelo real no
  disponible produce un 503 con un código estable.
- Toda ejecución que lo use lo declara: `/salud` publica `modelo_activo` y
  `registrar_ejecucion.py` lo copia al registro, en lugar de suponerlo.
- Las tres pruebas de contrato del modelo real se **omiten** con el motivo escrito,
  y hoy se omiten incluso con la clave presente: la fixture `entorno_limpio` la
  borra en cada prueba. Ejecutadas a mano el 08-12-2026, dos de las tres
  afirmaciones no se cumplen (`generar` entrega una lista de bloques y el caso
  sin contexto lo resuelve la cadena, no el modelo). El detalle está en
  `docs/medicion_modelo_real.md`; destrabarlas es tarea pendiente.
- Se retira cuando se cumple la condición de la tabla; mientras tanto, se
  conserva como red de seguridad para las pruebas y para el día sin cuota. Con la
  medición del 08-12-2026 la condición **no** se cumple: el modelo real dio
  `modelo_activo: real` pero 13 de 14 escenarios, no 14 de 14.

## Cómo se ejecuta, con y sin respaldo

```bash
# Modo normal: el doble atiende, sin red ni cuota.
docker compose up -d --build --wait

# Se pide el modelo real y no hay clave ni permiso: falla a la vista.
MODELO_ACTIVO=real GEMINI_API_KEY= docker compose up -d --wait

# Se pide el modelo real, no está y el respaldo está permitido: atiende.
MODELO_ACTIVO=real GEMINI_API_KEY= PERMITIR_RESPALDO=1 docker compose up -d --wait
```
