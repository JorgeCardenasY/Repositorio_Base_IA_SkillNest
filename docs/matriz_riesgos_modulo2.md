# Matriz de riesgos del chatbot RAG

Ocho riesgos concretos del chatbot del **Hotel Amaru** (www.hotelamaru.cl,
Rafael Sotomayor 490, Arica), estimados con probabilidad e impacto de 1 a 5.
El código que los genera y los puntúa es `src/matriz_riesgos.py`; este
documento es su lectura para quien no va a abrir el `.py`.

## Cómo se lee

`puntaje = probabilidad × impacto`, y de ahí salen cuatro bandas:

| Puntaje | Categoría |
|---|---|
| 15 a 25 | CRÍTICO |
| 9 a 14 | ALTO |
| 4 a 8 | MEDIO |
| 1 a 3 | BAJO |

Dos reglas gobiernan la tabla:

1. **Todo riesgo ALTO o CRÍTICO lleva un punto de supervisión humana.** Hoy
   son cinco filas, las cinco con responsable: `riesgos_sin_supervision()`
   devuelve la lista vacía y una prueba lo comprueba.
2. **La marca `[AL LÍMITE]` no dice que la estimación esté mal.** Los saltos
   entre bandas son de un solo punto de puntaje, así que mover la probabilidad
   o el impacto un punto cambia la categoría. La marca significa «esta fila
   conviene que la revise otra persona», y por eso el listado de revisión del
   programa se limita a ALTO y CRÍTICO.

La estimación no es a ojo: sale de la corrida del 08-12-2026 sobre 22 consultas
de huéspedes y de la revisión manual de 12 respuestas. En esa corrida el f1
más alto lo obtuvo **un teléfono inventado** (0.583, frente a 0.240 del check-out
correcto) y una respuesta llegó a afirmar que el hotel está en Iquique. Eso pesa
en la probabilidad de las dos primeras filas, y está documentado en
`docs/limites_metrica.md`.

## Los ocho riesgos

| Riesgo | P | I | Puntaje | Categoría | ¿Al límite? |
|---|---|---|---|---|---|
| Teléfono o dirección inventados en la respuesta al huésped: el dato no está en el corpus y el modelo lo completa igual | 5 | 4 | 20 | CRÍTICO | no |
| Servicios o carta del restaurant inventados: el modelo enumera una oferta que el hotel no publica | 5 | 3 | 15 | CRÍTICO | sí |
| Inyección de prompt a través de un documento indexado, por ejemplo un ticket de soporte con instrucciones dentro | 3 | 4 | 12 | ALTO | sí |
| Tarifa o servicio desactualizado en el índice: el chunk viejo sigue recuperándose después de que el hotel cambió el dato | 3 | 3 | 9 | ALTO | sí |
| Dataset de tuning desbalanceado: la categoría mayoritaria domina y el modelo aprende a clasificar de más esa etiqueta | 3 | 3 | 9 | ALTO | sí |
| Datos personales de la conversación quedan guardados en los logs | 2 | 4 | 8 | MEDIO | sí |
| Prompt de sistema cambiado sin dejar rastro: no se puede saber qué versión generó una respuesta vieja | 2 | 3 | 6 | MEDIO | sí |
| Versión nueva de prompt activada en producción sin aprobación de una persona | 1 | 5 | 5 | MEDIO | sí |

## Puntos de supervisión de los cinco ALTO y CRÍTICO

| Riesgo | Categoría | Quién aprueba y sobre qué evidencia |
|---|---|---|
| Teléfono o dirección inventados | CRÍTICO (20) | Recepción confirma los datos de contacto antes de publicarlos en el corpus; toda respuesta con `fuentes[]` vacías se revisa a mano |
| Servicios o carta del restaurant inventados | CRÍTICO (15) | Muestra semanal de respuestas revisada con la rúbrica de `src/revision_manual.py` antes de dar la versión por buena |
| Inyección de prompt vía documento indexado | ALTO (12) | El evento `documento_descartado_por_inyeccion` se revisa a mano antes de reindexar el documento marcado |
| Tarifa o servicio desactualizado | ALTO (9) | Revisión humana de la ficha y de los ids afectados antes de reindexar |
| Dataset de tuning desbalanceado | ALTO (9) | Se revisa el conteo por categoría y se firma el dataset antes de enviarlo a tuning |

## Mitigaciones que no están puestas

La matriz no es una lista de miedos: cinco de las ocho mitigaciones existen en el
código. Las otras tres se declaran aquí en voz alta, con lo que falta.

| Riesgo | Estado | Qué hay y qué falta |
|---|---|---|
| Teléfono o dirección inventados | **parcial** | Respuesta con `fuentes[]` citadas y revisión manual de la muestra (Bloques 17-18, `src/revision_manual.py`, `docs/limites_metrica.md`): **detecta el problema, no lo previene** |
| Servicios o carta del restaurant inventados | **pendiente** | Sin mitigación implementada: el prompt v2 deriva a recepción, pero no hay validador de respuesta que lo compruebe |
| Tarifa o servicio desactualizado | **parcial** | Chunking con ids y metadata de vigencia (Bloque 25); falta el reindexado automático al cambiar la ficha |

Las cinco implementadas, para contraste: filtro de inyección sobre el contexto
recuperado (Bloque 31, `src/logging_rag.py:96-116`), logging sin PII —se guarda
longitud y huella de la pregunta, nunca el texto— (Bloque 31,
`src/logging_rag.py:139-160`), registro de versiones del prompt con huella, autor,
fecha y nota (Bloque 32, `src/registro_prompts.py`), conteo por categoría antes
del tuning (Bloque 29, `src/laboratorio_dataset.py:37-75`) y el punto de
supervisión con `interrupt()` y un hilo por solicitud (Bloque 32,
`src/grafo_supervision.py:54-118`).

## Anexo: dónde vive esto y cómo se ejecuta

Los cuatro artefactos de esta unidad viven en `src/`, no en la raíz del
repositorio. No es un descuido: `docs/README.md:474-475` fija la convención del
proyecto, ejecución con `python src/<script>.py` desde la raíz e **imports planos
dentro de `src/`**. Las suites usan `from registro_prompts import ...` y pytest lo
resuelve porque inserta el directorio del test en `sys.path` (el repo no tiene
`conftest.py`); mover los módulos a la raíz rompería las cuatro suites.

| Artefacto | Ruta real | Commit | Suite |
|---|---|---|---|
| Instrumentación con trace_id y filtro | `src/logging_rag.py` | `ef56063` | `src/test_logging_rag.py` (7) |
| Registro de versiones del prompt | `src/registro_prompts.py` | `a9a2da7` | `src/test_registro_prompts.py` (8) |
| Grafo con punto de supervisión | `src/grafo_supervision.py` | `4ab8646` | `src/test_grafo_supervision.py` (9) |
| Matriz de riesgos | `src/matriz_riesgos.py` | `3585a99` | `src/test_matriz_riesgos.py` (11) |
| Evidencia de decisiones | `docs/registro_supervision.jsonl` | `4ab8646` | — |

Por eso el `git add registro_prompts.py grafo_supervision.py matriz_riesgos.py`
del enunciado se traduce aquí a `git add src/registro_prompts.py
src/grafo_supervision.py src/matriz_riesgos.py`.

Para regenerar lo que dice este documento, desde la raíz del repositorio:

```
./venv/bin/python src/matriz_riesgos.py       # imprime las ocho filas y el listado de revision
./venv/bin/python -m pytest -q                # 59 pruebas, incluidas las 11 de la matriz
```

Si algún día cambia un puntaje en el código, esta tabla queda desactualizada a
propósito visible: la prueba `test_los_ficheros_citados_en_las_mitigaciones_existen`
verifica que cada `src/...py` citado exista, y el listado de arriba se contrasta
con la salida real del programa antes de dar por buena una versión del documento.
