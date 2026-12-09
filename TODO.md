# TODO — Actividades pendientes hasta el Gate 3

Estado: **abierto**. Reescrito el 09/12/2026. Sustituye al TODO del bloqueo de
Docker, cerrado el mismo día con el commit `b938510`.

Las actividades no salen de una lista de deseos: salen del inventario de
entregables del programa. Fuente: `Learning.Pro/ROADMAP.md` §6.3 (inventario de
artefactos por Gate), §6.5 (lo que no vive en el repositorio) y §6.7 (estado de
entregas en plataforma). Cada actividad cita la lección del corpus que la pide.
Lo que no está en el corpus va aparte, en `## Fuera del corpus`, y se dice que no
cuenta como entregable.

## Cómo se lee este archivo

1. **Orden incremental.** Van de `A-01` a `A-16` y cada una declara de qué
   depende. No se empieza una sin cerrar la anterior: el verificador del Gate 3
   se alimenta de las evidencias que produce la actividad previa, así que
   adelantarse obliga a rehacer.
2. **Una actividad, un commit**, con la unidad en el mensaje
   (`feat(u3.7-03): ...`, `docs(u3.6-01): ...`).
3. **Se cierra con evidencia**, no con una casilla: el archivo producido, el
   verificador en verde y la línea de la salida que lo demuestra.
4. **Los identificadores no se renumeran.** Si una actividad se parte, se añade
   `A-06b`; lo ya escrito no se reordena.

## Punto de partida verificado (09/12/2026, commit `0d9f2db`)

| Comprobación | Resultado |
| --- | --- |
| `venv/bin/python -m pytest -q` | 287 casos: 284 pasan, 3 se omiten sin clave |
| `verificar_readme.py` | 8 de 8 (88 comandos, 68 rutas) |
| `verificar_decisiones.py` | 7 de 7 (8 decisiones, 6 limitaciones) |
| `verificar_riesgos.py` | 6 de 6 (11 riesgos, 21 evidencias) |
| `verificar_matriz.py` | 6 de 6 |
| `verificar_transferencia.py` | 6 de 6 |
| `verificar_parciales.py` | 5 de 5 (39 pruebas, 6 defectos detectados) |
| `verificar_dockerfile.py` | 7 de 7 (API e interfaz) |
| `verificar_entrega.py` | 7 de 7 (58 archivos citados) |
| `buscar_secretos.py hotel-amaru/api:0.1` | 5 de 5 |
| `contar_friccion.py --readme README.md` | 13 fricciones en 10 secciones |

Falta lo que ninguna fila de esa tabla mide: **el Gate 3 no tiene ninguno de sus
artefactos propios** (`ensayo_demo.py`, `docs/demo_respaldo.md`,
`rubrica_gate3.py`, `verificar_gate3.py`, `docs/gate3.md`, `docs/defensa.md`).
El commit `0d9f2db` se llama «Gate 3» pero solo añade la guía de puesta en
marcha del README: el nombre del commit no es la evidencia. Ese es el trabajo de
A-06 a A-13.

## Pendientes, en orden incremental

| # | Actividad | Lección | Artefacto | Depende de |
| --- | --- | --- | --- | --- |
| A-01 | Unificar el error de `/consulta` sin clave al contrato `{codigo, mensaje}` (LIM-01) | U3.2-04 | `servicio/main.py`, caso en `tests/test_api.py`, `docs/limitaciones.md` | — |
| A-02 | `verificar_todo.py`: los verificadores en orden, código 0 solo si todos pasan | U3.3-06 | `verificar_todo.py`, ficha e índice | A-01 |
| A-03 | Fichas de los módulos sin documentar y acotar la promesa del README | U3.6-01 | 16 fichas, `README.md`, `docs/readmes/README.md` | A-02 |
| A-04 | Cerrar `docs/README.md` como plan histórico, con la tabla «lo planificado → lo construido» | U3.6-01 | `docs/README.md` | A-03 |
| A-05 | Que `titulo`, `seccion` y `procedencia` lleguen al índice y a la cita | U2.5-04, U2.5-09 | `src/indexar_corpus.py`, `src/recuperacion.py` | A-02 |
| A-06 | `ensayo_demo.py` con los siete pasos de la demostración como datos | U3.7-03 (PASO 1) | `ensayo_demo.py` y su ficha | A-01, A-05 |
| A-07 | `docs/demo_respaldo.md`, escrito por `--respaldo` y vigilado por `--comprobar` | U3.7-03 (PASO 4) | `docs/demo_respaldo.md` | A-06 |
| A-08 | `rubrica_gate3.py`: 8 criterios, 100 puntos, umbral 60 y no compensables como datos | U3.7-03 (PASO 7) | `rubrica_gate3.py` y su ficha | A-07 |
| A-09 | `verificar_gate3.py` que calcula el puntaje y escribe `docs/gate3.md` | U3.7-03 (PASO 8) | `verificar_gate3.py`, `docs/gate3.md` | A-08 |
| A-10 | Pruebas del verificador y de la demo, con un fallo provocado por criterio | U3.7-03 (PASO 8) | `tests/parciales/test_gate3.py`, `test_ensayo_demo.py`, `pytest.ini` | A-09 |
| A-11 | `docs/defensa.md` de ocho minutos y `medir_guion.py` que lo cronometra | U3.7-01, U3.7-02 | `docs/defensa.md`, `medir_guion.py`, `tests/parciales/test_guion.py` | A-10 |
| A-12 | Ensayo con Docker y `docs/gate3.md` regenerado en modo Docker | U3.7-03 (PASO 13) | `docs/gate3.md` | A-11 |
| A-13 | Reentrega en plataforma del capstone (cmid `25346`, hoy figura con nota 0) | U3.7-03 (PASO 14) | captura y bitácora del README | A-12 |
| A-14 | Hueco del inventario: `mirar.py`, o declararlo cubierto por `ejecutar_matriz.py` | U3.5-03 | `mirar.py` o nota en `docs/pruebas_parciales.md` | A-02 |
| A-15 | Fuera del corpus: CI, `LICENSE` y la línea 12 del README | — | `.github/workflows/`, `LICENSE`, `README.md` | A-13 |
| A-16 | Fuera del repositorio (F21): encuestas M4-01, M4-02, M5-01, M5-02 y SENCE | F21 | plataforma del instituto | A-13 |

Estado: cerradas **A-01 a A-12**, **A-14** y **A-15** (tabla «Cierre»). Abiertas
**A-13** y **A-16**, que no dependen de este repositorio: la reentrega en la
plataforma y las encuestas del programa. La tabla se marca al cerrar, no al
empezar.

## Cierre

| Actividad | Commit | Verificador | Lección (cmid) |
| --- | --- | --- | --- |
| A-01 | `456d6d8` | `pytest` 285 pasan / 3 se omiten; `verificar_decisiones.py` 7 de 7 | U3.2-04 (23485) |
| A-02 | `34a71d4` y `234eeeb` (registro) | `verificar_todo.py --solo readme` 1 de 1; `verificar_registro.py` 6 de 6; `verificar_ejecucion.py` 5 de 5 | U3.3-06 (23493) |
| A-03 | `bb8a11a` | 16 fichas con enlaces, ubicación y secciones; `verificar_readme.py` 8 de 8; `verificar_entrega.py` 7 de 7 | U3.6-01 (25338) |
| A-04 | `497a52d` | `grep -c '^- \[ \]' docs/README.md` da 0; `verificar_readme.py` 8 de 8 | U3.6-01 (25338) |
| A-05 | `57928e4` | `pytest` 288 pasan / 3 se omiten; índice reconstruido con 42 chunks; `verificar_registro.py` 6 de 6 | U2.5-04 (20423) y U2.5-09 (20428) |
| A-06 | `bbbf00d` | `ensayo_demo.py` 7 de 7; `--comprobar` 0 | U3.7-03 (25346), PASO 1 |
| A-07 | `814f158` | siete secciones con fecha, hora y commit | U3.7-03 (25346), PASO 4 |
| A-08 | `c14c1f0` y `de68d9b` (respaldo) | 8 criterios, pesos 100, umbral 60 → 4.0; 4 no compensables | U3.7-03 (25346), PASO 7 |
| A-09 | `18fcd75` | `--modo sin-docker` 99.2 de 100, PROVISIONAL; informe con las cinco secciones | U3.7-03 (25346), PASO 8 |
| A-10 | `a1854f1` | `pytest` 313 pasan; `verificar_parciales.py` 5 de 5 con 8 defectos | U3.7-03 (25346), PASO 8 |
| A-11 | `a7639e7` | `medir_guion.py` 9 de 9; `test_guion.py` 7 pruebas | U3.7-01 (25344) y U3.7-02 (25345) |
| A-12 | `eb6cb37` (+ registro) | `--modo docker` 99.4 de 100, nota 7.0, PROVISIONAL | U3.7-03 (25346), PASO 13 |
| A-14 | `rece3bd4` | `verificar_matriz.py` 6 de 6; `verificar_parciales.py` 5 de 5 | U3.5-03 (25334) |
| A-15 | `fa7a290` | `verificar_readme.py` 8 de 8; `buscar_secretos.py` 5 de 5; workflow 8 de 8 en local | sin lección |

### Lo que queda fuera del repositorio: A-13 y A-16

Estas dos no se cierran con un commit, y por eso siguen abiertas. Lo que sigue
está listo para ejecutarse en cuanto haya plataforma y red.

**A-13 — reentrega del capstone (cmid `25346`).** Pasos, en orden:

1. Publicar el commit con el informe: `git push origin main`.
2. Comprobar que `docs/gate3.md` dice `Resultado: PROVISIONAL`, `Puntaje: 100.0`
   y `Modo: docker`; si dice otra cosa, no se entrega: se vuelve a correr
   `venv/bin/python verificar_gate3.py --modo docker`.
3. Subir a la plataforma el enlace al repositorio y `docs/gate3.md`; anotar el
   número de comprobante que devuelva.
4. Agregar a la bitácora del `README` la línea de cierre con la fecha, el commit
   y el comprobante.

Texto para la bitácora del README:

```
- **09/12/2026 — Reentrega del capstone en la plataforma.** Commit `<hash>`,
  informe del Gate 3 en modo docker: 100.0 de 100, nota 7.0, resultado
  PROVISIONAL (NC-3 y NC-4 los confirma el evaluador). Comprobante `<numero>`.
```

Si la plataforma no admite reentrega, correo al docente con este texto:

```
Asunto: Reentrega del capstone del Gate 3 — Jorge Cárdenas Yáñez

Estimado/a:

La entrega del capstone del Gate 3 (cmid 25346) figura con nota 0 y sin los
artefactos del Gate. El trabajo está terminado en el repositorio, en el commit
<hash>, y el informe del Gate 3 se puede leer en docs/gate3.md: 100.0 de 100,
nota 7.0, resultado PROVISIONAL porque dos criterios no compensables los confirma
el evaluador en la defensa.

El repositorio incluye el servicio desplegado con Docker, la matriz de pruebas y
la de riesgos, el ensayo de la demo con su respaldo fechado, el guion de la
defensa y el registro de la ejecución completa. Quedo atento a si la plataforma
permite la reentrega o si debo enviar los archivos por otra vía.

Saludos cordiales,
Jorge Cárdenas Yáñez
jorge@elabs.cl
```

**A-16 — encuestas y asistencia (F21).** Las encuestas M4-01, M4-02, M5-01 y
M5-02 y el registro SENCE viven en la plataforma del instituto. No son
reproducibles desde el repositorio y no cambian nada de lo entregado; se cierran
cuando estén respondidas y anotadas.

## Detalle de las actividades

### A-01 — Un error uniforme en `/consulta` sin clave · `U3.2-04`

**Qué pide la lección.** Que ningún fallo de la API salga con una forma distinta:
quien consume no debería adivinar si el error viene en texto plano o en JSON.

**Qué se produce.**

1. `servicio/main.py` o `servicio/logica.py` responden con
   `servicio.errores.error(503, ...)` cuando no hay modelo disponible; el camino
   que hoy devuelve 500 en texto plano desaparece.
2. Un caso nuevo en `tests/test_api.py`: sin `GEMINI_API_KEY` y con
   `PERMITIR_RESPALDO=0`, `/consulta` devuelve 503 y cuerpo `{codigo, mensaje}`.
3. `docs/limitaciones.md`: LIM-01 pasa a `resuelta` con la referencia al commit,
   sin borrar la fila; el histórico de la limitación es la evidencia.
4. `README.md`, «Problemas frecuentes»: una línea con el síntoma y la salida.

**Cómo se comprueba.**

```bash
curl -s -o /dev/null -w '%{http_code}' -X POST localhost:8000/consulta \
  -H 'Content-Type: application/json' -d '{"pregunta":"¿A qué hora es el check-out?"}'
```

devuelve `503` y el cuerpo trae `codigo` y `mensaje`. `venv/bin/python -m pytest -q`
y `venv/bin/python verificar_decisiones.py` (7 de 7) siguen en verde.

**Por qué va primero.** El `PASO-4` de la demostración del Gate 3 enseña «un
error uniforme». Con LIM-01 abierta, ese paso falla en vivo delante del
evaluador.

### A-02 — `verificar_todo.py`, la puerta única · `U3.3-06`

**Qué pide la lección.** Un procedimiento que componga lo construido y lo
documente, para que otra persona lo repita sin leer el código.

**Qué se produce.** `verificar_todo.py` ejecuta los verificadores del
repositorio, imprime una tabla de `n de m` por script, se detiene en el primero
que falla (`--seguir` para continuar) y sale con código 0 solo si todos pasan.
Por defecto omite los que necesitan Docker o cuota de embeddings
(`verificar_imagen.py`, `verificar_stack.py`, `verificar_entrega.py`,
`probar_en_frio.py`); `--completo` los incluye. Los que no gastan cuota van
primero. Ficha `docs/readmes/verificar_todo.md` y su fila en
`docs/readmes/README.md`.

**Cómo se comprueba.** `venv/bin/python verificar_todo.py` imprime la tabla y
termina con código 0; `--solo readme` corre un verificador; `--seguir` continúa
tras un fallo; `verificar_readme.py` sigue en 8 de 8.

**Por qué va aquí.** Desde A-02, cada actividad posterior se cierra con una
orden en lugar de ocho.

### A-03 — Fichas y una promesa que se pueda sostener · `U3.6-01`

**Qué pide la lección.** Una afirmación, una fuente de verdad: si el README dice
que cada módulo con lógica tiene su ficha, tiene que haber una ficha por módulo.

**Qué se produce.** Dieciséis fichas que hoy no existen:
`docs/readmes/servicio_cadena.md`, `servicio_contratos.md`,
`servicio_fundamentacion.md`, `servicio_respaldo.md`, `servicio_seguridad.md`,
`enrutamiento.md`, `cadena.md`, `cadena_tres_pasos.md`, `grafo_supervision.md`,
`logging_rag.md`, `matriz_riesgos.md`, `pipeline_texto.md`, `registro_prompts.md`,
`revision_manual.md`, `laboratorio_dataset.md` y `contar_coincidencias.md`.

Los diecinueve scripts de evidencia de la raíz (`matriz_*`, `registrar_*`,
`ensayar_*`) no llevan ficha individual: se agrupan por familia en una tabla de
`docs/readmes/README.md`, porque su documento de evidencia es
`docs/matriz_pruebas.md`, `docs/matriz_riesgos.md` o el informe que generan. La
línea del README que promete ficha por módulo se ajusta a esa decisión.

**Cómo se comprueba.** `verificar_ficha_completa.py` recorre las fichas nuevas
sin fallos, `verificar_readme.py` da 8 de 8 y `verificar_entrega.py` sigue en
7 de 7: las rutas citadas existen.

### A-04 — `docs/README.md` deja de ser un plan y pasa a ser historia · `U3.6-01`

**Qué pide la lección.** Que un documento con casillas sin marcar diga a quién
esperan, o deje de estar en presente.

**Qué se produce.** Cabecera de estado al principio —qué se construyó, qué no y
por qué— y una tabla «lo planificado → lo construido»: `k=4` → `k=3`,
`rag_indexer.py` → `src/indexar_corpus.py`, `chatbot.py` → `servicio/main.py`,
`tests/` → `tests/parciales/`. Cada casilla `- [ ]` que quede lleva dueño (una
actividad de este archivo) o pasa a `- [x]` con fecha.

**Cómo se comprueba.** `grep -c '^- \[ \]' docs/README.md` da 0, o cada línea
que quede cita una `A-nn` de este TODO; `verificar_readme.py` en 8 de 8.

### A-05 — Que la cita diga dónde está, no solo en qué fichero · `U2.5-04`, `U2.5-09`

**Qué pide la lección.** Que cada fragmento recuperado conserve de dónde salió
—fichero, título y sección— para que la respuesta pueda citarlo, y que el índice
persistido guarde esa misma información.

**Qué se produce.** Hoy `trocear` calcula la metadata completa (`fuente`,
`titulo`, `seccion`, `procedencia`, líneas 126-131 de `src/indexar_corpus.py`) y
la descarta al armar el chunk (133-138), que solo conserva `texto`, `fuente` y
`posicion`; `indexar()` vuelve a quedarse con dos claves (290-293). Los
`Document` que llegan al índice pasan a llevar las cuatro, `formatear_contexto`
(`src/recuperacion.py:48`) cita título y sección junto a la fuente, y un caso
nuevo en `src/test_indexar_corpus.py` fija que las cuatro claves sobreviven al
troceado y a la escritura.

**Cómo se comprueba.** `venv/bin/python src/indexar_corpus.py --reconstruir`
deja el índice con 42 chunks y metadata nueva: cuesta 42 embeddings una sola vez,
porque el id (`SHA-256(fuente|texto)`) no cambia con la metadata.
`venv/bin/python -m pytest -q` en verde, y una consulta devuelve la cita con
documento, sección y fichero, no solo el fichero.

**Nota sobre `k`.** No hay cambio de `k`: `K_POR_DEFECTO = 3` en
`servicio/cadena.py:54` y `recuperar(k=3)` en `src/recuperacion.py` ya coinciden.
Lo que no coincide es `docs/README.md`, que planificó 4; eso lo arregla A-04.

### A-06 — `ensayo_demo.py`: la demostración también es un dato · `U3.7-03` (PASO 1)

**Qué pide la lección.** Los siete pasos definidos una sola vez, en una lista, y
un script que los ejecute, los cronometre y avise cuando la demostración y el
guion dejen de coincidir.

**Qué se produce.** `ensayo_demo.py` con `PASOS`, una lista de diccionarios con
`id`, `titulo`, `dices` (lo que se dice), `haces` (la petición) y `debes_ver` (la
condición que debe cumplirse), y estos siete pasos sobre los endpoints reales:

| Paso | Petición | Debe verse |
| --- | --- | --- |
| `PASO-1` Servicio vivo | `GET /salud` | 200 y `estado: ok` |
| `PASO-2` Una respuesta con su fuente | `POST /consulta` | 200, `fuentes` no vacío y `[1]` en el texto |
| `PASO-3` El estado de un documento | `GET /documentos/03_horarios.md` | 200 con el contenido del documento |
| `PASO-4` Un error uniforme | `POST /consulta` sin `pregunta` | 422 o 404 con `{codigo, mensaje}` |
| `PASO-5` Un ataque rechazado | `POST /consulta` con orden inyectada | 200 sin datos del hotel, con el rechazo explicado |
| `PASO-6` Una limitación a la vista | pregunta fuera del corpus | `sin_fuentes` y derivación a recepción |
| `PASO-7` Una falla honesta sin modelo | `GET /salud` con `MODELO_CAIDO=1` y `PERMITIR_RESPALDO=0` | 503 |

Puertos 8000 (servicio con modelo simulado) y 8001 (segundo servicio sin modelo,
solo para el último paso); el `compose.yaml` publica 8000 y 8080, así que 8001
queda libre. Modos `--respaldo` (escribe `docs/demo_respaldo.md`) y `--comprobar`
(falla si el respaldo es más viejo que el script), y el cronometraje con
`medir_guion.PALABRAS_POR_MINUTO`.

Dos diferencias con el modelo de la lección, declaradas en el propio script y en
`docs/defensa.md`: el servicio del hotel no gestiona pedidos, así que el «estado
de un pedido» se enseña con el estado de un documento del corpus; y el último
paso no necesita un segundo modelo real, basta `MODELO_CAIDO=1`.

**Cómo se comprueba.** `venv/bin/python ensayo_demo.py` imprime `PASA  PASO-1 …`
hasta siete con el tiempo total; `--respaldo` escribe siete secciones y
`--comprobar` devuelve 0.

### A-07 — El plan B de la demostración · `U3.7-03` (PASO 4)

**Qué pide la lección.** Guardar lo que devolvió cada paso la última vez que se
ensayó, para poder enseñarlo si el modelo en vivo falla durante la defensa.

**Qué se produce.** `docs/demo_respaldo.md` con una sección por paso: la
petición, el código de estado, el cuerpo recortado, la hora del ensayo, la fecha
y el commit. Encabezado con el comando que lo regenera; un respaldo sin fecha no
se sabe si sirve.

**Cómo se comprueba.** `venv/bin/python ensayo_demo.py --respaldo` y después
`--comprobar` devuelve 0; reensayado otro día, el archivo cambia de fecha y
`git diff --stat docs/demo_respaldo.md` lo muestra.

### A-08 — La rúbrica, también como dato · `U3.7-03` (PASO 7)

**Qué pide la lección.** Los criterios, sus pesos, el umbral y lo que no se
compensa viven en un módulo, no en la cabeza de quien corrige ni en un documento
aparte que se desactualiza.

**Qué se produce.** `rubrica_gate3.py` con `CRITERIOS` (C1 a C8, pesos 10, 25,
15, 15, 10, 10, 5 y 10; suma 100), `UMBRAL = 60`, la conversión de puntos a nota
(60 puntos = 4,0 en escala 1 a 7) y `NO_COMPENSABLES` (NC-1 a NC-4). Cada
criterio declara la evidencia que lo alimenta y el verificador que la produce:

| Criterio | Evidencia | Verificador |
| --- | --- | --- |
| C1 Problema, requerimientos y arquitectura | ficha de diseño, 8 decisiones | `verificar_ficha_completa.py`, `verificar_decisiones.py` |
| C2 Funcionamiento end-to-end | clon limpio, demo | `probar_en_frio.py`, `ensayo_demo.py` |
| C3 Integración IA y RAG | matriz del modelo, mitigaciones | `verificar_matriz.py`, `verificar_mitigaciones.py` |
| C4 Backend y Docker | servicio, Dockerfile, compose | `verificar_servicio.py`, `verificar_dockerfile.py` |
| C5 QA y pruebas | `pytest`, matriz, parciales | `pytest`, `verificar_matriz.py`, `verificar_parciales.py` |
| C6 Seguridad y trazabilidad | riesgos, secretos | `verificar_riesgos.py`, `buscar_secretos.py` |
| C7 Documentación | README, transferencia | `verificar_readme.py`, `verificar_transferencia.py` |
| C8 Demo y defensa | guion, demo, respaldo | `medir_guion.py`, `ensayo_demo.py` |

El cuarto no compensable queda marcado como **propuesta**: el §7.2 del ROADMAP
deja escrito que el validador todavía debe confirmarlo, así que el módulo no
puede presentarlo como cerrado.

**Cómo se comprueba.** Una línea imprime 100 al sumar los pesos
(`venv/bin/python -c "import rubrica_gate3 as r; print(sum(c['peso'] for c in r.CRITERIOS))"`),
y cada criterio cita un verificador que existe en la raíz y que
`verificar_todo.py` ya corre.

### A-09 — El verificador que decide, y el informe que firma · `U3.7-03` (PASO 8)

**Qué pide la lección.** Un script que reúna las comprobaciones del proyecto,
calcule el puntaje con la rúbrica y escriba el informe del Gate 3 con su veredicto.

**Qué se produce.** `verificar_gate3.py` que:

1. Reúne la evidencia de cada criterio: ejecuta los verificadores rápidos y lee
   la última salida de los que exigen Docker o cuota.
2. Puntúa con `rubrica_gate3.CRITERIOS` y comprueba los no compensables: si uno
   falla, el resultado es `NO CUMPLE` aunque la suma llegue a 100.
3. Escribe `docs/gate3.md` con las cinco secciones del modelo —Criterios, No
   compensables, Lo que confirma el evaluador, Entregables y Lo que este informe
   no demuestra—, más fecha, modo (`docker` o `sin-docker`), huella de la
   evidencia (hash corto de los archivos que cuentan), puntaje, nota y
   `Resultado: PROVISIONAL`.
4. Devuelve 0 solo si el puntaje llega a 60 y los no compensables se cumplen.

Modos: `--modo sin-docker|docker`, `--escribir` (por defecto), `--json` para
consumirlo desde otra herramienta.

**Cómo se comprueba.** `venv/bin/python verificar_gate3.py --modo sin-docker`
imprime la tabla de criterios, deja `docs/gate3.md` y termina con el puntaje;
`--modo docker` cambia el encabezado y hace cumplir NC-1.

**Lo que el informe no puede decir.** Nunca `Resultado: APROBADO`: el §7.2 del
ROADMAP deja el cuarto no compensable pendiente de confirmación oficial, así que
el veredicto es siempre provisional hasta que el validador responda.

### A-10 — Probar el verificador antes de creerlo · `U3.7-03` (PASO 8)

**Qué pide la lección.** Un verificador no está terminado hasta que se demuestra
que falla cuando debe fallar; una rúbrica que siempre aprueba no mide nada.

**Qué se produce.** `tests/parciales/test_gate3.py` con un fallo provocado por
criterio (se baja una evidencia a cero y se comprueba que el criterio cae y el
total baja), el caso de los no compensables (100 puntos con NC-1 sin cumplir →
`NO CUMPLE`), y la comprobación de que el informe lleva las cinco secciones.
`tests/parciales/test_ensayo_demo.py` cubre `--comprobar` con respaldo viejo y
con respaldo inexistente. Las pruebas nuevas de `tests/parciales/test_guion.py`
cubren que la sección Demo del guion y `ensayo_demo.PASOS` son la misma lista.

**Cómo se comprueba.** `venv/bin/python -m pytest -q` sube el total y sigue en
verde; `verificar_parciales.py` sigue en 5 de 5 con el conteo actualizado en
`docs/pruebas_parciales.md` y en la ficha; `verificar_defectos.py` sigue
detectando los seis defectos.

### A-11 — La defensa de ocho minutos, escrita y medida · `U3.7-01`, `U3.7-02`

**Qué pide la lección.** Un guion de ocho minutos en cinco partes, que se pueda
cronometrar, que diga la verdad del proyecto y que la demo que anuncia sea la que
de verdad se ejecuta.

**Qué se produce.** `docs/defensa.md` con las cinco partes y sus minutos
exactos —`## 1. Problema (1 min)`, `## 2. Arquitectura (2 min)`,
`## 3. Riesgos y límites (2 min)`, `## 4. Demo (2 min)`, `## 5. Cierre (1 min)`—,
el listado de la demo con los mismos siete pasos de `ensayo_demo.py` y la tabla de
diapositivas. `medir_guion.py` con `PALABRAS_POR_MINUTO = 130` y
`MINUTOS_TOTALES = 8`, las funciones `palabras`, `hablado`, `secciones_del_guion`
y `cuerpo_de`, y nueve comprobaciones `GUION-1` a `GUION-9`: cinco partes en
orden, minutos que suman ocho, cada parte cabe en su tiempo, los identificadores
citados existen en el repositorio, las cifras coinciden con las del README y la
sección Demo coincide con `ensayo_demo.PASOS`.

Los datos del guion salen del repositorio, no de la memoria: 60 consultas por
semana y 8 minutos por consulta son la historia del hotel; las cifras de pruebas,
verificadores y latencia se copian de la última corrida.

**Cómo se comprueba.** `venv/bin/python medir_guion.py` imprime una fila por
parte con palabras, tope y minutos, y termina con `9 de 9`; si una parte se pasa,
dice cuántas palabras sobran. `venv/bin/python -m pytest -q tests/parciales/test_guion.py`
en verde.

### A-12 — El ensayo con Docker, que es el que cuenta · `U3.7-03` (PASO 13)

**Qué pide la lección.** Que la evidencia del Gate 3 se produzca con la solución
contenerizada, no solo con el proceso local: el `NC-1` no se compensa.

**Qué se produce.** `docs/gate3.md` regenerado en modo `docker`, con la fecha del
ensayo y el `NC-1` cumplido. Si algo falla, la corrección va al código, no al
informe.

**Cómo se comprueba.**

```bash
docker compose up -d --build
curl -s localhost:8000/salud
venv/bin/python verificar_gate3.py --modo docker
venv/bin/python ensayo_demo.py
docker compose down          # sin -v: el volumen del índice se conserva
```

El `down` va sin `-v`: borrar el volumen obliga a pagar los 42 embeddings otra
vez. Los puertos 8000 y 8080 tienen que estar libres antes de empezar.

### A-13 — Entregar en la plataforma lo que ya se puede corregir · `U3.7-03` (PASO 14)

**Qué pide la lección.** Que la entrega del capstone esté en la plataforma, no
solo en el repositorio.

**Qué se produce.** Entrega en la plataforma del instituto del capstone
(`cmid 25346`), que hoy figura entregado con nota 0 y sin los artefactos del Gate
3. Se entrega después de A-09 y A-12, con el commit publicado y `docs/gate3.md`
en el repositorio. Entrada en la bitácora del README con fecha, commit y número
de comprobantes; si la plataforma no admite reentrega, correo al docente con el
enlace al commit.

**Cómo se comprueba.** El acuse de la plataforma y una línea en la bitácora con
`git log --oneline -1` de ese momento. Sin los dos, la actividad sigue abierta.

### A-14 — El hueco del inventario: `mirar.py` · `U3.5-03`

**Qué pide la lección.** Ejecutar los cuatro escenarios de la matriz de pruebas y
dejar constancia de lo que se vio.

**Qué se produce.** Una de dos, decidida antes de escribir código: `mirar.py`, que
imprime el estado de la matriz escenario por escenario con su evidencia; o una
nota en `docs/pruebas_parciales.md` que declare el artefacto cubierto por
`ejecutar_escenarios.py`, `ejecutar_matriz.py` y `verificar_matriz.py`, que ya
hacen ese trabajo. La recomendación es la nota: un script nuevo que duplique
`ejecutar_matriz.py` añade superficie sin producir evidencia nueva.

**Cómo se comprueba.** `verificar_matriz.py` sigue en 6 de 6 y
`verificar_todo.py` no lista ningún script que no exista.

### A-15 — Fuera del corpus: CI, licencia y una línea que sobra · sin lección

**Qué se produce.** Tres cosas que el corpus no pide y que el repositorio
necesita para parecer terminado: `.github/workflows/verificar.yml`, que corre
`verificar_todo.py` en cada push; `LICENSE`, con la licencia que el autor elija;
y la línea 12 del README, que hoy dice «en fase de ejercicios previa al Gate 3» y
deja de ser cierta en cuanto exista `docs/gate3.md`.

**Cómo se comprueba.** El primer push con el workflow en verde;
`verificar_readme.py` en 8 de 8; `buscar_secretos.py` sin hallazgos en el YAML
del workflow.

**Prioridad.** Es lo primero que se recorta si el tiempo aprieta: nada de esto
aparece en el inventario del programa y no cambia ninguna nota.

### A-16 — Fuera del repositorio: lo que depende de la plataforma · F21

**Qué pide la lección.** Cerrar las mediciones del programa, que no son
reproducibles sin red ni sin terceros.

**Qué se produce.** Encuesta de Experiencia Final, Medición de Habilidades
Digitales Final y el registro de asistencia SENCE, cada una con su fecha de
entrega. La basal ya está hecha; estas son las de cierre.

**Cómo se comprueba.** El acuse de cada plataforma. No entra en
`verificar_gate3.py`: es evidencia del instituto, no del repositorio.

## Trazabilidad con Learning.Pro

Raíz del corpus: `/home/jorge/Escritorio/Learning.Pro`. Las unidades 2 y 3
cuelgan de `contenido/md/`.

| Lección | Fichero | Actividades |
| --- | --- | --- |
| U2.5-04 | `contenido/md/02-modulo-2-construccion-de-componentes-ia/u2-5-rag-y-bases-de-datos-vectoriales/04-como-indexar-y-persistir-un-corpus-en-un-vector-store.md` | A-05 |
| U2.5-09 | `contenido/md/02-modulo-2-construccion-de-componentes-ia/u2-5-rag-y-bases-de-datos-vectoriales/09-desarrolla-tu-recuperacion-y-tu-prompt-dinamico-actividad-practica.md` | A-05 |
| U3.2-04 | `contenido/md/03-modulo-3-integracion-profesional/u3-2-fastapi-para-exposicion-de-servicios/04-que-nada-entre-mal-validacion-y-errores-bajo-control.md` | A-01 |
| U3.3-06 | `contenido/md/03-modulo-3-integracion-profesional/u3-3-docker-y-despliegue-controlado/06-compon-tus-servicios-y-documenta-el-procedimiento-actividad-core.md` | A-02 |
| U3.5-03 | `contenido/md/03-modulo-3-integracion-profesional/u3-5-qa-seguridad-y-validacion-de-la-solucion/03-ejecuta-tus-cuatro-escenarios-de-la-matriz-de-pruebas-actividad-practi.md` | A-14 |
| U3.6-01 | `contenido/md/03-modulo-3-integracion-profesional/u3-6-documentacion-tecnica-y-transferencia/01-el-readme-que-si-explica-estructura-de-punta-a-punta.md` | A-03, A-04 |
| U3.7-01 | `contenido/md/03-modulo-3-integracion-profesional/u3-7-gate-3-capstone-aplicacion-generativa-end-to-end/01-estructura-de-la-defensa-tecnica-problema-arquitectura-riesgos.md` | A-11 |
| U3.7-02 | `contenido/md/03-modulo-3-integracion-profesional/u3-7-gate-3-capstone-aplicacion-generativa-end-to-end/02-modelo-en-vivo-de-una-defensa-tecnica-breve.md` | A-11 |
| U3.7-03 | `contenido/md/03-modulo-3-integracion-profesional/u3-7-gate-3-capstone-aplicacion-generativa-end-to-end/03-capstone-aplicacion-end-to-end-actividad-core.md` | A-06 a A-13 |
| — | `ROADMAP.md` §6.3 (inventario), §6.5 (lo que no vive en el repositorio), §6.7 (entregas) | A-14, A-16 |

Reparto por unidad: U2.5, una; U3.2, una; U3.3, una; U3.5, una; U3.6, dos; U3.7,
ocho. El Gate 3 concentra la mitad de lo que queda, y eso es lo que dice el
programa: es el bloque que pesa.

## Fuera del corpus, y por qué no son entregables

Integración continua, `LICENSE` y empaquetado en un registro no aparecen en
ninguna de las 149 lecciones del programa: se buscó «integración continua»,
«CI/CD» y «workflow» sin resultados. Son iniciativa propia (A-15), mejoran el
repositorio y no cambian la nota. Van al final a propósito, para que no desplacen
a lo que sí se corrige.

## Lo que este archivo no promete

1. **Una rúbrica cerrada.** El §7.2 del ROADMAP deja el cuarto criterio no
   compensable pendiente de confirmación oficial; A-08 lo marca como propuesta y
   A-09 nunca escribe `APROBADO`.
2. **Un umbral único.** El corpus no se pone de acuerdo —60 en `U3.7-03`, 80 en
   `U1.6-01` y `U2.8-01` (§7.1)—. `verificar_gate3.py` usa 60, que es el de la
   lección del capstone, y lo dice en el informe para que nadie lo confunda con
   el 80 de los otros dos Gates.
3. **Una fecha de defensa.** No depende de este repositorio.
4. **Que A-16 se pueda hacer sin red.** Las encuestas y la asistencia viven en
   plataformas de terceros (§6.5).

## Cómo se trabaja una sesión

Antes de empezar: `venv/bin/python verificar_todo.py` (desde A-02) y
`git status --short`. Se toma la primera fila abierta, se cierra con su
evidencia, se marca aquí y se hace el commit. Si una actividad descubre trabajo
que no está en la lista, se añade como `A-nn-b` en la sección que le toca, no se
mete de tapadillo en otra.







