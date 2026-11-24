# Hotel Amaru — Chatbot RAG: plan de construcción

> Documento de trabajo **previo a la implementación**. No sustituye a
> [`ficha_diseno_funcional.md`](ficha_diseno_funcional.md), que es el entregable
> formal del curso; este README describe **cómo se construye** lo que la ficha
> define.
>
> | Campo | Valor |
> |---|---|
> | Versión | 0.1 (borrador pre-implementación) |
> | Fecha | 25-11-2026 |
> | Autor | Jorge Cárdenas Yáñez |
> | Estado | 🟡 Diseño cerrado, código sin escribir |
> | Alcance | MVP del chatbot RAG para el Hotel Amaru (Arica, Chile) |

## 0. Cómo leer este documento

1. **§1–§4** explican qué se construye y por qué.
2. **§5–§8** fijan la estructura de carpetas, el modelo de datos y el corpus.
3. **§9–§14** son el roadmap: fases, cronograma, ruta crítica, puerta de salida,
   recortes y riesgos.
4. **§15** reúne las convenciones del repositorio que hay que respetar.
5. **§16** es el **TODO** consolidado: tareas con ID, prioridad y estado.

## 1. Resumen ejecutivo

Se construye un chatbot que responde preguntas sobre el Hotel Amaru en español e
inglés, usando **RAG** sobre una base de conocimiento curada en JSON y un
**vector store local (Chroma)**. El bot no reserva, no cobra y no inventa: cuando
la pregunta sale del ámbito o falta un dato, deriva a recepción.

| Aspecto | Decisión |
|---|---|
| Enfoque | RAG con recuperación léxico-semántica (vector store obligatorio por la actividad) |
| Modelo | `gemini-3.6-flash` vía `langchain-google-genai` |
| Vector store | Chroma local, colección única, distancia coseno |
| Unidad de indexado | 1 fichero JSON = 1 chunk (sin *splitter*) |
| Corpus | 14 unidades × 2 idiomas = **28 ficheros** |
| Idiomas | Español e inglés, enlazados por `par_id` |
| Precios | Solo en `datos/tarifas.json`; nunca en el texto de una unidad |
| Contacto y WiFi | Solo en `datos/hotel_amaru.json`; se inyectan, no se indexan |
| Publicación | Se indexa únicamente `estado = "aprobado"` y `sensibilidad = "publica"` |
| Exposición | CLI (`python src/chatbot.py "..."`) + función `responder()` |
| Datos del hotel | `origen: "demostracion"` hasta que recepción los valide |

## 2. Problema y objetivo

Recepción y gerencia atienden por WhatsApp y formulario un volumen creciente de
consultas repetitivas: horarios, desayuno, estacionamiento, wifi,
características de las habitaciones y condiciones de las tarifas. El objetivo del
MVP es **deflexionar** esas consultas con respuestas verificables y, cuando la
consulta requiere una persona, **derivar con contexto** en lugar de dejar al
huésped sin respuesta.

Fuera del objetivo: reservar, cobrar, modificar reservas existentes, gestionar
quejas o sustituir al personal de recepción.

## 3. Alcance del MVP

### 3.1 Requerimientos funcionales

| ID | Requerimiento | Estado |
|---|---|---|
| RF-01 | Información general del hotel, sus habitaciones y tarifas rack | Escrito en §2 de la ficha |
| RF-02 | Responder en español e inglés | Escrito en §2 de la ficha |
| RF-03 | Derivar a recepción a huéspedes con reserva | Escrito en §2 de la ficha |
| RF-04 | Responder **solo** con la base de conocimiento, citando fuentes | Propuesto |
| RF-05 | Fallback + derivación si el proveedor falla o no hay contexto suficiente | Propuesto |
| RF-06 | Registrar metadatos de la interacción (sin PII) para evaluar | Propuesto |

### 3.2 Requerimientos no funcionales

| ID | Requerimiento | Umbral | Cómo se mide |
|---|---|---|---|
| RNF-01 | Latencia | p95 ≤ 8 s por turno con RAG | `evaluar_chatbot.py` sobre 20 turnos |
| RNF-02 | Costo | ≤ US$0,003 por conversación de 5 turnos | Tokens × tarifa del modelo |
| RNF-03 | Precisión de intención | ≥ 90 % | 30 casos etiquetados |
| RNF-04 | Fidelidad | 0 datos inventados | 20 respuestas revisadas a mano |
| RNF-05 | Cobertura de derivación | 100 % de los casos etiquetados | Set de `derivar_si` |
| RNF-06 | Bilingüe | 100 % en el idioma de la consulta | 10 casos ES + 10 EN |
| RNF-07 | Resiliencia | 3 reintentos ante 429/5xx + fallback | Prueba con dobles |
| RNF-08 | Recuperación ante fallo | Fallback + derivación en < 30 s | Prueba con proveedor caído |
| RNF-09 | Recuperación (hit rate@4) | ≥ 0,90 y MRR ≥ 0,80 | 36 `preguntas_ejemplo` |
| RNF-10 | Reproducibilidad del índice | Rebuild idempotente, 28 chunks | `--rebuild` dos veces |
| RNF-11 | Privacidad | Sin PII en logs; `.env` fuera de git | Revisión + `.gitignore` |
| RNF-12 | Pruebas sin red | Suite completa sin cuota | `pytest` con mocks |
| RNF-13 | Trazabilidad | 100 % de respuestas con `fuentes` válidas | Validación del contrato JSON |

### 3.3 Alcance

- **Imprescindible:** RF-01, RF-02, RF-03.
- **Deseable:** RF-04, RF-05, RF-06.
- **Fuera de alcance:** reservas, pagos, PMS/channel manager, agente humano en
  vivo, fine-tuning, OCR, idiomas distintos de ES/EN, memoria conversacional y
  widget embebible.

## 4. Arquitectura

```
Pregunta del huésped
      │
      ▼
[1] Detección de idioma + intención
      │
      ├─ fuera de ámbito / requiere persona ──► Plantilla de derivación
      │                                          (wa.me / tel: / mailto:)
      ▼
[2] Recuperación: top-k=4 sobre Chroma
      (filtro por idioma, vigencia y estado=aprobado)
      │
      ▼
[3] Bloque de contexto: fragmentos + tarifas vigentes + datos de contacto
      │
      ▼
[4] Gemini con prompt de sistema y salida JSON validada con pydantic
      │
      ▼
{ respuesta, fuentes[], intencion, derivar, idioma }
```

### 4.1 Decisiones y su motivo

| Decisión | Elección | Motivo |
|---|---|---|
| Modelo | `gemini-3.6-flash` | Ya integrado en el repo (`cliente.py`, `cadena.py`); costo y latencia adecuados |
| Embeddings | Modelo Gemini con dimensión fijada | Evita dos proveedores y dos facturas |
| Vector store | Chroma 1.5.9 local, persistente | Sin servidor, sin costo, reproducible; `index_meta.json` guarda la receta |
| Recuperación | Similitud = `1 − distancia` (coseno) | Evita el error clásico de usar la distancia como si fuera similitud |
| Orquestación | Una sola cadena LangChain | Menos superficie de fallo que un agente multi-paso |
| Contrato de salida | JSON + pydantic | Permite validar `fuentes`, `intencion` y `derivar` en tests |
| Exposición | CLI + `responder()` | Sin dependencias nuevas (FastAPI no está instalado) |
| Empaquetado | `venv` + `requirements.txt` pinneado | Único mecanismo ya soportado por el repo |

## 5. Dónde vive el MVP

El MVP **es** el repositorio; no se crea una carpeta `mvp/`. Los módulos usan
imports planos (`from cliente import ...`) y `src/cliente.py` resuelve el `.env`
con `parents[1]`; un subdirectorio rompería ambas cosas.

```
plantilla-repositorio-base/
├── .env                     existe, no versionado
├── .gitignore               + indice/
├── pytest.ini               testpaths = src
├── requirements.txt         + langchain, langchain-chroma, chromadb, numpy
│
├── datos/                   NUEVA · versionada · ~30 KB
│   ├── hotel_amaru.json
│   ├── tarifas.json
│   └── conocimiento/        28 fichas + _plantilla.json + _guia_llenado.md
│
├── indice/                  NUEVA · generada · ignorada por git
│   └── index_meta.json
│
├── prompts/
│   ├── banco.py             existe, no se toca
│   └── rag.py               NUEVO: prompt del sistema
│
├── src/
│   ├── rag_config.py        NUEVO: rutas, modelo, top_k, umbral
│   ├── validar_conocimiento.py
│   ├── rag_indexer.py
│   ├── rag_retriever.py
│   ├── chatbot.py
│   ├── evaluar_chatbot.py
│   ├── resultados_evaluacion.json
│   └── test_*.py
│
└── docs/
    ├── ficha_diseno_funcional.md
    ├── plantilla_base_conocimiento.md
    ├── evaluacion_chatbot.md
    ├── README.md            ← este documento
    └── readmes/*.md
```

### 5.1 Qué se versiona

| Ruta | Naturaleza | ¿Git? | Motivo |
|---|---|---|---|
| `datos/` | fuente de verdad | Sí | Es el entregable revisable de la actividad |
| `src/` | código y tests | Sí | Lógica del MVP |
| `prompts/rag.py` | prompt del sistema | Sí | Se versiona con el código que lo usa |
| `docs/` | diseño y evidencia | Sí | Ficha, guía y resultados |
| `indice/` | derivado | **No** | Se reconstruye con `--rebuild`; evita binarios obsoletos |
| `.env` | secreto | **No** | Ya ignorado |

`tests/` sigue reservado para pruebas de integración; las unitarias viven en
`src/`, junto al código, como ya ocurre con `src/test_cliente.py`.

## 6. Modelo de datos

### 6.1 Unidad de conocimiento

Un fichero JSON = un chunk. Campos:

| Campo | Tipo | Obligatorio | Regla |
|---|---|---|---|
| `id` | string | Sí | `amaru:{tema}:{idioma}:v{version}` |
| `version` | int | Sí | ≥ 1; coincide con la última entrada de `historial` |
| `estado` | enum | Sí | `borrador` \| `aprobado` \| `retirado` |
| `origen` | enum | Sí | `demostracion` \| `oficial` |
| `idioma` | enum | Sí | `es` \| `en` |
| `par_id` | string | Sí | `id` de la unidad equivalente en el otro idioma |
| `tipo` | enum | Sí | `servicio` \| `habitacion` \| `politica` \| `ubicacion` \| `contacto` \| `tarifa_condiciones` |
| `tema` | string | Sí | `snake_case`, único por idioma |
| `ref_tarifa` | string \| null | Condicional | Obligatorio si `tipo = habitacion`, salvo `habitaciones_resumen` |
| `titulo` | string | Sí | 1–80 caracteres |
| `contenido` | string | Sí | 60–350 palabras, autosuficiente, sin precios ni contacto |
| `palabras_clave` | string[] | Sí | ≥ 3 |
| `sinonimos` | string[] | No | Expresiones reales del huésped |
| `preguntas_ejemplo` | string[] | Sí | Exactamente 3; son el set de evaluación |
| `no_afirmar` | string[] | Sí | ≥ 1 |
| `derivar_si` | string[] | Sí | ≥ 1 |
| `vigencia` | objeto | Sí | `desde` / `hasta` en ISO 8601 |
| `fuente` | string | Sí | Documento o reunión + fecha |
| `aprobado_por` | string \| null | Condicional | Obligatorio si `estado = aprobado` |
| `fecha_aprobacion` | string \| null | Condicional | Obligatorio si `estado = aprobado` |
| `sensibilidad` | enum | Sí | `publica` \| `interna` |
| `historial` | objeto[] | Sí | ≥ 1 entrada con `version`, `fecha`, `cambio`, `autor` |

### 6.2 Tarifas

`datos/tarifas.json` es la **única** fuente de importes:

```json
{
  "moneda_base": "CLP",
  "vigencia": { "desde": "2026-01-01", "hasta": "2026-12-31" },
  "habitaciones": [
    {
      "id": "estandar",
      "nombre": "Habitación Estándar",
      "tarifa_rack": { "CLP": 45000, "USD": 50 },
      "incluye_desayuno": false,
      "notas": "Sujeta a disponibilidad. Impuestos no incluidos."
    }
  ]
}
```

### 6.3 Datos del hotel

`datos/hotel_amaru.json` concentra lo que **no** se indexa:

```json
{
  "nombre": "Hotel Amaru",
  "direccion": "Sotomayor 490, Arica, Chile",
  "telefono": "+56 9 0000 0000",
  "whatsapp": "+56 9 0000 0000",
  "email": "recepcion@hotelamaru.cl",
  "horario_recepcion": "07:00-23:00",
  "wifi": { "ssid": "HotelAmaru", "clave_en_recepcion": true }
}
```

Estos valores son de **demostración** y deben reemplazarse por los oficiales.

## 7. Corpus de conocimiento (14 unidades)

| # | `tema` | `tipo` | Cubre | Deriva si |
|---|---|---|---|---|
| 1 | `ubicacion` | ubicacion | Dirección, referencias, distancias caminables | Piden coordenadas, ruta GPS o traslado |
| 2 | `contacto_recepcion` | contacto | Horario de atención y canales oficiales | Piden una persona concreta o reportan urgencia |
| 3 | `checkin_checkout` | servicio | Horarios, salida tardía, guarda de equipaje | Confirman su llegada o modifican su reserva |
| 4 | `desayuno` | servicio | Horario, modalidad, alergias, inclusión según tarifa | Confirman si **su** reserva lo incluye |
| 5 | `estacionamiento` | servicio | Existencia, costo, capacidad, altura | Preguntan disponibilidad para fechas |
| 6 | `wifi` | servicio | Cobertura, costo, uso aceptable | Reportan una falla |
| 7 | `politicas_mascotas` | politica | Admisión, tamaño, costo, zonas | Reservan con mascota |
| 8 | `accesibilidad` | servicio | Ascensor, rampas, baño adaptado | Requieren una habitación adaptada |
| 9 | `tarifa_condiciones` | tarifa_condiciones | Cómo funcionan las tarifas, impuestos | Piden total, descuento o reserva |
| 10 | `habitaciones_resumen` | habitacion | Índice de los 4 tipos | Comparan precios o disponibilidad |
| 11 | `habitacion_estandar` | habitacion | Capacidad, camas, amenities | Piden cuna, cama extra o mascota |
| 12 | `habitacion_superior` | habitacion | Ídem, con sus diferencias | Ídem |
| 13 | `habitacion_suite` | habitacion | Ídem, con sala de estar | Ídem |
| 14 | `habitacion_familiar` | habitacion | Ídem, para grupos | Ídem |

**Deseables, fuera del MVP:** `medios_pago` y `cancelacion` (absorbidos por
`tarifa_condiciones`), `transporte_aeropuerto`, `servicios_adicionales`,
`que_hacer_cerca`.

## 8. Reglas de validación

`src/validar_conocimiento.py` debe comprobar:

1. JSON bien formado y UTF-8.
2. Campos obligatorios presentes y sin `null` donde no se permite.
3. `id`, `version`, `idioma`, `tema` y `tipo` coherentes entre sí.
4. `contenido` entre 60 y 350 palabras.
5. Sin `$`, sin `CLP`, sin `USD`, sin teléfonos ni emails en `contenido`.
6. Sin promesas de disponibilidad ("siempre hay", "garantizado", "todas las
   habitaciones").
7. `par_id` apunta a un fichero existente y la relación es simétrica.
8. `version` coincide con la última entrada de `historial`.
9. `aprobado_por` y `fecha_aprobacion` presentes si `estado = aprobado`.
10. `tema` único por idioma.
11. `ref_tarifa` obligatorio en `tipo = habitacion`, salvo `habitaciones_resumen`.
12. `ref_tarifa` existe en `tarifas.habitaciones[].id` y la cobertura es
    bidireccional (cada tarifa tiene ficha ES y EN).
13. `vigencia.desde` ≤ `vigencia.hasta`.

## 9. Roadmap de implementación

```
R0 Spike ──► R1 Plantilla + validador ──► R2 Corpus 28 fichas ──► R3 Indexador
                                                                    │
                                                                    ▼
                                              R4 Recuperación + umbral
                                                                    │
                                                                    ▼
                                              R5 Generación + derivación
                                                                    │
                                                                    ▼
                                              R6 Evaluación con números
                                                                    │
                                                                    ▼
                                              R7 Exposición + empaquetado
                                                                    │
                                                                    ▼
                                              R8 Ficha + documentación
```

| Fase | Objetivo | Entregables | Criterio de aceptación | Esfuerzo |
|---|---|---|---|---|
| **R0** | Eliminar el riesgo técnico | Spike en venv desechable; decisión Chroma/FAISS | `PersistentClient` crea, consulta y persiste | 2–3 h |
| **R1** | Contrato de datos | Plantilla, guía, validador, tests | Las 13 reglas tienen test; `pytest` verde sin red | 5–6 h |
| **R2** | Corpus de demostración | 28 fichas + `tarifas.json` + `hotel_amaru.json` | Validador en 0 errores; 14 pares; `ref_tarifa` cruzado | 6–8 h |
| **R3** | Índice reproducible | `rag_indexer.py`, `index_meta.json`, tests | Rebuild idempotente: 28 chunks, no 56 | 4–5 h |
| **R4** | Recuperación | `rag_retriever.py`, umbral calibrado | hit rate@4 ≥ 0,90; MRR ≥ 0,80 | 3–4 h |
| **R5** | Generación | `chatbot.py`, `prompts/rag.py`, contrato JSON | Intención ≥ 90 %; derivación 100 %; 0 precios inventados | 6–8 h |
| **R6** | Evaluación | `evaluar_chatbot.py`, `docs/evaluacion_chatbot.md` | p95 ≤ 8 s; ≤ US$0,003; 20 respuestas revisadas | 5–6 h |
| **R7** | Exposición y empaquetado | CLI, `pytest.ini`, `requirements.txt` | Instalación limpia reproduce todo | 3–4 h |
| **R8** | Ficha y documentación | §2, §3, §5, fichas por fichero | Sin `[COMPLETAR]` en §2/§3 | 4–5 h |

**Total: 36–49 h** (9–12 sesiones de 4 h).

### R0 — Spike de compatibilidad

- [ ] Crear venv desechable en `/tmp/spike-rag`.
- [ ] Instalar `chromadb==1.5.9`, `langchain-chroma==1.2.0`, `numpy`.
- [ ] Probar `PersistentClient` + `add` + `query` con 3 vectores.
- [ ] Verificar reinicio del proceso y persistencia.
- [ ] Si falla: probar `faiss-cpu==1.16.0` con la misma interfaz.
- [ ] Registrar versiones en `requirements.txt`.
- [ ] Anotar la decisión en `docs/decision-arquitectura.md`.

### R1 — Plantilla y validador

- [ ] `datos/conocimiento/_plantilla.json`.
- [ ] `datos/conocimiento/_guia_llenado.md` (campo por campo, con ejemplos).
- [ ] `src/validar_conocimiento.py` con las 13 reglas.
- [ ] `src/test_validar_conocimiento.py` con un caso por regla y casos límite.
- [ ] `docs/plantilla_base_conocimiento.md`.

### R2 — Corpus de demostración

- [ ] `datos/hotel_amaru.json` y `datos/tarifas.json`.
- [ ] 14 fichas ES + 14 EN con `origen: "demostracion"`.
- [ ] `ref_tarifa` cruzado con las 4 habitaciones.
- [ ] Validador en 0 errores.

### R3 — Indexador

- [ ] `src/rag_config.py` con rutas absolutas desde `Path(__file__).parents[1]`.
- [ ] `src/rag_indexer.py`: `--rebuild`, `--incremental`, ids deterministas.
- [ ] `indice/index_meta.json`: modelo, dimensión, `source_hash`.
- [ ] `indice/` en `.gitignore`.
- [ ] Tests con `EphemeralClient` y embeddings falsos (sin cuota).

### R4 — Recuperación

- [ ] `src/rag_retriever.py` con `top_k=4` y filtros por idioma y vigencia.
- [ ] `similitud = 1 − distancia`.
- [ ] Calibración del umbral: tabla in-domain vs out-of-domain.
- [ ] Medición de hit rate@4 y MRR sobre las 36 preguntas.

### R5 — Generación

- [ ] `prompts/rag.py` con el prompt de sistema y las reglas duras.
- [ ] `src/chatbot.py`: `responder()`, contrato pydantic, `fuentes`.
- [ ] Inyección de tarifas y datos de contacto desde JSON.
- [ ] Derivación con `wa.me`, `tel:` y `mailto:` generados desde `hotel_amaru.json`.
- [ ] Fallback por falta de contexto y por fallo del proveedor.
- [ ] Reutilizar `cliente.py` (reintentos y costo), sin duplicar lógica.

### R6 — Evaluación

- [ ] `src/evaluar_chatbot.py` con los seis números.
- [ ] 36 preguntas del corpus + 10 fuera de ámbito.
- [ ] Revisión manual de 20 respuestas (fidelidad).
- [ ] `docs/evaluacion_chatbot.md` con la tabla de resultados.
- [ ] `src/resultados_evaluacion.json` como evidencia.

### R7 — Exposición y empaquetado

- [ ] CLI `python src/chatbot.py "..."`.
- [ ] `pytest.ini` con `testpaths = src`.
- [ ] `requirements.txt` regenerado con `pip freeze`.
- [ ] Prueba en venv limpio.
- [ ] Actualizar `README.md` raíz y `docs/readmes/README.md`.

### R8 — Ficha y documentación

- [ ] Corregir erratas de §1 (ver T-31).
- [ ] §2: RF-04/05/06 y RNF-01…13 con umbral y método.
- [ ] §2: alcance (imprescindible/deseable/fuera).
- [ ] §3: diagrama + una frase por decisión.
- [ ] §5: hitos tomados de §9 de este documento.
- [ ] Ficha en `docs/readmes/` por cada `.py` nuevo.

## 10. Cronograma por sesiones

| Sesión | Contenido | Hito verificable |
|---|---|---|
| S1 | R0 | Chroma consulta en Python 3.14 o se decide FAISS |
| S2 | R1 | Validador con tests |
| S3–S4 | R2 | 28 fichas aprobadas por el validador |
| S5 | R3 | Reindexado idempotente |
| S6 | R4 | Tabla de calibración del umbral |
| S7–S8 | R5 | `responder()` con JSON válido y derivación |
| S9–S10 | R6 | Informe con números reales |
| S11 | R7 | Instalación limpia reproducible |
| S12 | R8 | Ficha cerrada + tag `mvp-v0.1` |

## 11. Ruta crítica y paralelización

- **Ruta crítica:** R0 → R1 → R2 → R3 → R4 → R5 → R6 → R7 → R8.
- **Paralelizable:** la redacción de R2 con R0/R1; el CLI de R7 contra un
  retriever falso; la documentación de R8 de forma incremental.
- **No paralelizable:** R4 necesita R3; R5 necesita el umbral de R4; R6
  necesita R5.

## 12. Puerta de salida del MVP

En una máquina limpia:

1. `pip install -r requirements.txt` funciona y declara LangChain, Chroma y numpy.
2. `python src/validar_conocimiento.py datos/conocimiento` termina con 0 errores.
3. `python src/rag_indexer.py --rebuild` reconstruye el índice desde cero.
4. `pytest` pasa sin tráfico de red.
5. `python src/chatbot.py "¿A qué hora es el desayuno?"` responde en español con
   `fuentes`, y lo mismo en inglés.
6. `python src/evaluar_chatbot.py` imprime hit rate@4, MRR, intención,
   derivación, fidelidad y p95.
7. `docs/ficha_diseno_funcional.md` §2 y §3 no contienen `[COMPLETAR]`.

## 13. Plan de recorte (en este orden)

1. Bajar el corpus a 8 unidades (16 ficheros).
2. Sustituir el endpoint HTTP por CLI.
3. No montar CI.
4. Reducir la evaluación de 36 a 20 preguntas.

**No recortar:** validador, derivación, regla de precios fuera del corpus y tests
sin red.

## 14. Riesgos

| Riesgo | Se detecta en | Mitigación |
|---|---|---|
| Chroma no instala en Python 3.14 | R0 | FAISS 1.16.0 con la misma interfaz |
| Cambios de API en LangChain | R3 | Versiones fijadas y envoltorio fino |
| Datos del hotel incompletos | R2 | `origen: demostracion`; reemplazar es editar JSON |
| Umbral mal calibrado | R4 | Tabla in-domain/out-of-domain antes de fijarlo |
| Cuota 429 en la evaluación | R6 | Pausas entre consultas y pruebas offline |
| Deriva de `requirements.txt` | R7 | `pip freeze` + venv limpio |
| Alcance que crece | Todas | §3.3 escrito y cerrado |

## 15. Convenciones del proyecto

| Tema | Convención |
|---|---|
| Ejecución | `python src/<script>.py` desde la raíz |
| Imports | Planos dentro de `src/` (`from rag_indexer import ...`) |
| Rutas | Absolutas desde `RAIZ = Path(__file__).resolve().parents[1]` |
| Tests | `src/test_*.py`, sin red, con mocks |
| pytest | `pytest.ini` apunta a `src` |
| Secretos | Solo en `.env`; nunca en código ni en JSON versionado |
| Commits | `feat(datos):`, `feat(rag):`, `test(...)`, `docs(...)` |
| Fichas | Una por `.py` en `docs/readmes/`, enlazada desde su índice |
| Idioma | Documentación en español; fichas de conocimiento en ES y EN |

## 16. TODO

### 16.1 Tabla consolidada

| ID | Tarea | Fase | Prioridad | Bloquea | Estado |
|---|---|---|---|---|---|
| T-01 | Spike Chroma/langchain-chroma en Python 3.14 | R0 | P0 | R3 | ⬜ |
| T-02 | Fijar versiones en `requirements.txt` | R0 | P0 | R7 | ⬜ |
| T-03 | Escribir `_plantilla.json` y `_guia_llenado.md` | R1 | P0 | R2 | ⬜ |
| T-04 | Implementar `validar_conocimiento.py` (13 reglas) | R1 | P0 | R2 | ⬜ |
| T-05 | Tests del validador con casos límite | R1 | P0 | R7 | ⬜ |
| T-06 | Redactar `hotel_amaru.json` y `tarifas.json` | R2 | P0 | R3 | ⬜ |
| T-07 | Redactar 9 fichas no-habitación ES/EN | R2 | P0 | R3 | ⬜ |
| T-08 | Redactar 4 fichas de habitación + resumen ES/EN | R2 | P0 | R3 | ⬜ |
| T-09 | Cruzar `ref_tarifa` con las 4 tarifas | R2 | P0 | R3 | ⬜ |
| T-10 | Implementar `rag_indexer.py` con `--rebuild` | R3 | P0 | R4 | ⬜ |
| T-11 | Tests del indexador sin cuota | R3 | P1 | R7 | ⬜ |
| T-12 | Añadir `indice/` a `.gitignore` | R3 | P0 | — | ⬜ |
| T-13 | Implementar `rag_retriever.py` y filtros | R4 | P0 | R5 | ⬜ |
| T-14 | Calibrar el umbral y medir hit rate@4 / MRR | R4 | P0 | R5 | ⬜ |
| T-15 | Escribir `prompts/rag.py` | R5 | P0 | R6 | ⬜ |
| T-16 | Implementar `chatbot.py` y el contrato pydantic | R5 | P0 | R6 | ⬜ |
| T-17 | Generar plantillas de derivación desde JSON | R5 | P0 | R6 | ⬜ |
| T-18 | Implementar fallback por falta de contexto y por fallo | R5 | P1 | R6 | ⬜ |
| T-19 | Implementar `evaluar_chatbot.py` | R6 | P0 | R8 | ⬜ |
| T-20 | Revisión manual de 20 respuestas | R6 | P1 | R8 | ⬜ |
| T-21 | Escribir `docs/evaluacion_chatbot.md` | R6 | P1 | R8 | ⬜ |
| T-22 | Añadir `testpaths = src` a `pytest.ini` | R7 | P1 | — | ⬜ |
| T-23 | Probar instalación en venv limpio | R7 | P1 | — | ⬜ |
| T-24 | Actualizar `README.md` raíz | R7 | P1 | — | ⬜ |
| T-25 | Corregir erratas de la ficha §1 (ver T-31) | R8 | P1 | — | ⬜ |
| T-26 | Completar §2 (RF-04/05/06 y RNF-01…13) | R8 | P0 | — | ⬜ |
| T-27 | Completar §3 (diagrama + decisiones) | R8 | P0 | — | ⬜ |
| T-28 | Completar §5 (hitos de §9) | R8 | P1 | — | ⬜ |
| T-29 | Fichas de `docs/readmes/` para los 6 `.py` nuevos | R8 | P1 | — | ⬜ |
| T-30 | Actualizar `docs/readmes/README.md` | R8 | P1 | — | ⬜ |
| T-31 | Erratas §1: `Arica ,`→`Arica,`; `sotomayor`→`Sotomayor`; `huespedes Walking`→`huéspedes walk-in`; `pagina`→`página`; `via`→`vía`; `Recepcćión`→`Recepción`; `Su alojamiento`→`su alojamiento` | R8 | P2 | — | ⬜ |
| T-32 | Eliminar el RNF-02 duplicado y vacío de §2 | R8 | P0 | — | ⬜ |
| T-33 | Decidir si la tarifa rack incluye impuestos | R2 | P0 | T-08 | ⬜ |
| T-34 | Confirmar los 4 tipos de habitación y sus nombres | R2 | P0 | T-08 | ⬜ |
| T-35 | Confirmar estacionamiento (existencia y condiciones) | R2 | P0 | T-07 | ⬜ |
| T-36 | Confirmar accesibilidad real | R2 | P0 | T-07 | ⬜ |
| T-37 | Confirmar política de mascotas | R2 | P0 | T-07 | ⬜ |
| T-38 | Confirmar horarios (check-in/out, desayuno, recepción) | R2 | P0 | T-07 | ⬜ |
| T-39 | Confirmar canales y horario de contacto | R2 | P0 | T-07 | ⬜ |
| T-40 | Confirmar si el wifi tiene costo o clave pública | R2 | P1 | T-07 | ⬜ |

### 16.2 Datos que debe validar recepción

Mientras no estén confirmados, las fichas llevan `origen: "demostracion"` y no
pueden pasar a `estado: "aprobado"`.

| # | Dato | Se usa en | Valor de demostración |
|---|---|---|---|
| 1 | Dirección y referencias | `ubicacion` | Sotomayor 490, a una cuadra de 21 de Mayo |
| 2 | Horario de recepción | `contacto_recepcion` | 07:00–23:00 |
| 3 | Teléfono, WhatsApp y email | `hotel_amaru.json` | Números ficticios |
| 4 | Check-in / check-out | `checkin_checkout` | 15:00 / 12:00 |
| 5 | Desayuno (horario y modalidad) | `desayuno` | 07:00–10:00, buffet |
| 6 | Estacionamiento | `estacionamiento` | Sin confirmar |
| 7 | Wifi (costo y cobertura) | `wifi` | Incluido en habitaciones |
| 8 | Mascotas | `politicas_mascotas` | No admitidas |
| 9 | Accesibilidad | `accesibilidad` | Ascensor y 1 habitación adaptada |
| 10 | Tipos de habitación y capacidades | 4 fichas + resumen | Estándar, superior, suite, familiar |
| 11 | Tarifa rack por tipo | `tarifas.json` | CLP 45.000–105.000 |
| 12 | Impuestos incluidos o no | `tarifa_condiciones` | No incluidos |
| 13 | Política de cancelación | `tarifa_condiciones` | Según tarifa contratada |

### 16.3 Decisiones abiertas

- [ ] Umbral de similitud: se fija en R4 con la tabla de calibración.
- [ ] Modelo de embeddings y dimensión: se fija en R0.
- [ ] HTTP/FastAPI: fuera del MVP; reevaluar tras R7.
- [ ] CI: fuera del MVP; no hay `.github/` en el repo.
- [ ] Reranking: post-MVP.
- [ ] Memoria conversacional: fuera del MVP (cada turno es independiente).

### 16.4 Backlog post-MVP

`medios_pago`, `transporte_aeropuerto`, `cancelacion`, `que_hacer_cerca`,
`servicios_adicionales`, widget embebible en la web, panel de edición de fichas,
métricas de deflexión, soporte multi-hotel, portugués.

### 16.5 Definition of Done global

- [ ] Los 28 ficheros pasan el validador.
- [ ] `--rebuild` es idempotente.
- [ ] `pytest` verde sin red.
- [ ] Las 7 condiciones de §12 se cumplen en venv limpio.
- [ ] Los 6 números de RNF están medidos y escritos.
- [ ] La ficha no tiene `[COMPLETAR]` en §1–§3.
- [ ] Cada `.py` nuevo tiene ficha en `docs/readmes/`.
- [ ] `git status` no muestra `indice/` ni `.env`.
- [ ] Tag `mvp-v0.1` creado.

## Anexo A — Plantilla de unidad

```json
{
  "id": "amaru:TEMA:IDIOMA:v1",
  "version": 1,
  "estado": "borrador",
  "origen": "demostracion",
  "idioma": "es",
  "par_id": "amaru:TEMA:OTRO_IDIOMA:v1",
  "tipo": "servicio",
  "tema": "tema_en_snake_case",
  "ref_tarifa": null,
  "titulo": "Título visible para el huésped",
  "contenido": "Texto autosuficiente, en tercera persona, una idea por frase, sin precios, sin disponibilidad y sin datos de contacto.",
  "palabras_clave": ["palabra1", "palabra2", "palabra3"],
  "sinonimos": ["expresión alternativa del huésped"],
  "preguntas_ejemplo": ["¿Pregunta 1?", "¿Pregunta 2?", "¿Pregunta 3?"],
  "no_afirmar": ["Afirmación que el bot no debe hacer"],
  "derivar_si": ["Situación concreta que pasa a recepción"],
  "vigencia": { "desde": "2026-01-01", "hasta": "2026-12-31" },
  "fuente": "Documento, correo o reunión + fecha",
  "aprobado_por": null,
  "fecha_aprobacion": null,
  "sensibilidad": "publica",
  "historial": [
    { "version": 1, "fecha": "2026-11-25", "cambio": "alta inicial", "autor": "Nombre" }
  ]
}
```

## Anexo B — Ejemplo mínimo (`desayuno`, ES)

```json
{
  "id": "amaru:desayuno:es:v1",
  "version": 1,
  "estado": "borrador",
  "origen": "demostracion",
  "idioma": "es",
  "par_id": "amaru:desayuno:en:v1",
  "tipo": "servicio",
  "tema": "desayuno",
  "ref_tarifa": null,
  "titulo": "Desayuno",
  "contenido": "El desayuno se sirve en el comedor del hotel. El horario es de lunes a viernes de 07:00 a 10:00 y los fines de semana de 07:30 a 10:30. La modalidad es buffet e incluye pan, café, té, jugo natural, fruta de temporada, huevos y fiambres. Las necesidades alimentarias especiales, como alergias o dietas sin gluten, se coordinan con recepción con al menos un día de anticipación. El desayuno puede estar incluido o no según la tarifa contratada, por lo que la inclusión debe confirmarse al momento de reservar.",
  "palabras_clave": ["desayuno", "buffet", "horario"],
  "sinonimos": ["breakfast", "primer almuerzo"],
  "preguntas_ejemplo": [
    "¿A qué hora es el desayuno?",
    "¿El desayuno está incluido en la tarifa?",
    "¿Tienen opciones sin gluten?"
  ],
  "no_afirmar": [
    "Que el desayuno está incluido en todas las tarifas",
    "Que se preparan menús especiales sin aviso previo"
  ],
  "derivar_si": [
    "El huésped pide confirmar si su reserva incluye desayuno",
    "El huésped informa una alergia grave"
  ],
  "vigencia": { "desde": "2026-01-01", "hasta": "2026-12-31" },
  "fuente": "Entrevista con recepción, 2026-11-20",
  "aprobado_por": null,
  "fecha_aprobacion": null,
  "sensibilidad": "publica",
  "historial": [
    { "version": 1, "fecha": "2026-11-25", "cambio": "alta inicial", "autor": "Jorge Cárdenas" }
  ]
}
```

## Anexo C — Glosario

| Término | Definición |
|---|---|
| Chunk | Fragmento indexado; aquí, una unidad JSON completa |
| Embedding | Vector que representa el significado del texto |
| hit rate@4 | Proporción de consultas cuyo tema aparece entre los 4 primeros resultados |
| MRR | Media del inverso de la posición del primer resultado correcto |
| top-k | Número de fragmentos recuperados por consulta |
| Fallback | Respuesta controlada cuando no hay contexto o falla el proveedor |
| Deflexión | Consulta resuelta sin intervención humana |
| `ref_tarifa` | Clave que une una ficha de habitación con su tarifa |

## Control de versiones del documento

| Versión | Fecha | Cambio |
|---|---|---|
| 0.1 | 25-11-2026 | Borrador pre-implementación: alcance, arquitectura, corpus, roadmap y TODO |

