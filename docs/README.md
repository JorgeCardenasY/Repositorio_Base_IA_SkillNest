# Hotel Amaru — Chatbot RAG: plan de construcción (histórico)

> Documento de trabajo **previo a la implementación**, cerrado el 09-12-2026. Ya no
> se actualiza: lo que se construyó vive en el repositorio y se explica en
> [`README.md`](../README.md). Este archivo conserva **lo que se planificó** y **en
> qué se diferenció de lo que hay**, para que la diferencia se pueda auditar.
>
> | Campo | Valor |
> |---|---|
> | Versión | 1.0 (histórico, cerrado) |
> | Fecha del plan | 25-11-2026 |
> | Fecha de cierre | 09-12-2026 |
> | Autor | Jorge Cárdenas Yáñez |
> | Estado | ⬛ Histórico: el plan de un MVP que se construyó distinto |
> | Alcance | MVP del chatbot RAG para el Hotel Amaru (Arica, Chile) |

## Cómo leer un documento histórico

1. Lo que sigue en presente es **lo que se pensó el 25-11-2026**, no una promesa
   pendiente.
2. La tabla «lo planificado → lo construido» dice qué cambió y dónde vive hoy.
3. Las casillas y las tareas se cerraron: las que no se hicieron dicen por qué, y
   lo que sigue abierto está en [`TODO.md`](../TODO.md), no aquí.

### Lo planificado → lo construido

| Lo planificado | Lo construido | Por qué cambió |
|---|---|---|
| `gemini-3.6-flash` | `gemini-3.6-flash` | Sin cambio |
| «Modelo Gemini con dimensión fijada» | `models/gemini-embedding-001` | El nombre concreto se fijó al escribir el indexador |
| Chroma local en `indice/` | Chroma local en `vectorstore/` | El nombre lo fija `src/indexar_corpus.py`; el plan lo llamó `indice/` antes de escribirlo |
| 28 fichas JSON de 14 unidades | 10 documentos `.md` en `datos/corpus_hotel/`, 42 chunks | El corpus real es documentación del hotel, no fichas por tema con 23 campos |
| 1 fichero = 1 chunk, sin *splitter* | Troceado con `RecursiveCharacterTextSplitter` y metadata por chunk | Un `.md` largo no cabe en un chunk útil, y la cita necesita título y sección |
| `top_k = 4` | `k = 3` | Se fijó al calibrar el umbral de distancia (0,62); el cuarto fragmento añadía ruido bajo el umbral |
| `src/rag_indexer.py` | `src/indexar_corpus.py` | El nombre que quedó al implementarlo |
| `src/rag_retriever.py` | `src/recuperacion.py` | Ídem |
| `src/chatbot.py` + CLI | `servicio/main.py` (FastAPI), `servicio/cadena.py` e `interfaz/main.py` en el puerto 8080 | La unidad 3 pidió servicio HTTP y despliegue con Docker, no una CLI |
| `src/evaluar_chatbot.py` | `src/evaluacion_recuperacion.py` (recuperación) y `src/contar_coincidencias.py` (calidad de respuesta) | Son dos mediciones distintas y se miden por separado |
| `src/validar_conocimiento.py` con 13 reglas | No se construyó: la forma la comprueban las pruebas y los verificadores | El corpus es texto, no fichas con campos obligatorios que validar |
| `src/rag_config.py` | Constantes en `src/indexar_corpus.py` y `servicio/config.py` | Dos sitios con una responsabilidad cada uno, en vez de un módulo de configuración que nadie más usa |
| `prompts/rag.py` | La instrucción vive en `servicio/cadena.py` (`INSTRUCCION`) y su versión en `prompts/registro.json` | Se mide y se ajusta donde se usa, y se versiona en el registro de prompts |
| Tests unitarios en `src/`, `tests/` para integración | `src/test_*.py` para los módulos de `src/`, `tests/` y `tests/parciales/` para el servicio; `pytest.ini` enumera los 27 archivos | La suite creció y se separó por pieza |
| «FastAPI no está instalado» | FastAPI en `requirements.txt`, servida por uvicorn | La unidad 3 la exigió, y el plan la había descartado para el MVP |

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

### Resultado de cada fase

Las casillas de la versión 0.1 se cerraron así. «Lo construido» nombra lo que hay hoy; «No se hizo» dice por qué, y lo que quedó abierto pasó a `TODO.md`.

| Fase | Lo planificado | Lo construido | Estado |
|---|---|---|---|
| R0 | Spike de Chroma en un venv desechable | Chroma persistente en `vectorstore/`, versiones en `requirements.txt` y decisión en `docs/decision-arquitectura.md` | Hecho |
| R1 | Plantilla, guía y validador de 13 reglas | No se hizo: el corpus es texto `.md` y su forma la cubren las pruebas y los verificadores | Descartado con motivo |
| R2 | 28 fichas JSON, tarifas y datos del hotel | 10 documentos en `datos/corpus_hotel/` | Hecho, con otro corpus |
| R3 | `rag_indexer.py` con `--rebuild` e `index_meta.json` | `src/indexar_corpus.py` con `--reconstruir`, identificador determinista y metadata por chunk | Hecho, con otro nombre |
| R4 | `rag_retriever.py`, `top_k=4`, similitud = 1 − distancia | `src/recuperacion.py`, `k=3` y umbral 0,62 medido | Hecho, con otros números |
| R5 | `chatbot.py`, prompt en `prompts/rag.py` y derivación | `servicio/cadena.py` con la instrucción, el contrato `{codigo, mensaje}`, el respaldo y el 503 | Hecho, como servicio HTTP |
| R6 | `evaluar_chatbot.py` con seis números | `src/evaluacion_recuperacion.py`, `src/contar_coincidencias.py`, `src/revision_manual.py` y `docs/matriz_modelo.md` | Hecho, repartido |
| R7 | CLI, `pytest.ini` y venv limpio | API en 8000 e interfaz en 8080 con `compose.yaml`; `probar_en_frio.py` clona y arranca | Hecho, con Docker |
| R8 | Ficha completa y fichas por fichero | Ficha con sus cinco secciones, 70 fichas y este documento cerrado | Hecho |

La puerta de salida del §12 y el plan de recorte del §13 describen el MVP que se pensó. El servicio entregado cumple su espíritu —instalación reproducible, índice reconstruible, pruebas sin red, respuesta con fuentes y ficha cerrada— con los comandos del [`README.md`](../README.md), no con los de esas listas.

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
| Imports | Planos dentro de `src/` (`from indexar_corpus import ...`), como quedó al implementarlo |
| Rutas | Absolutas desde `RAIZ = Path(__file__).resolve().parents[1]` |
| Tests | `src/test_*.py`, sin red, con mocks |
| pytest | `pytest.ini` enumera las 27 suites: las de `src/`, las de `tests/` y las de `tests/parciales/` |
| Secretos | Solo en `.env`; nunca en código ni en JSON versionado |
| Commits | `feat(datos):`, `feat(rag):`, `test(...)`, `docs(...)` |
| Fichas | Una por módulo con lógica (70); los scripts de evidencia y las suites se agrupan por familia en `docs/readmes/README.md` |
| Idioma | Documentación en español; fichas de conocimiento en ES y EN |

## 16. TODO

### 16.1 Tabla consolidada

Las cuarenta tareas `T-01` a `T-40` eran el plan de trabajo. No se marcan aquí: cada una está construida y su resultado se lee en «Lo planificado → lo construido», o quedó fuera del MVP por la razón que esa tabla dice. Lo que sigue abierto no vive en este archivo: está en [`TODO.md`](../TODO.md), con su actividad y su lección.

### 16.2 Datos que debe validar recepción

Plan de la versión 0.1: las fichas llevarían `origen: "demostracion"` y no
podrían pasar a `estado: "aprobado"`. El corpus construido no usa fichas con esos
campos: son diez documentos de texto en `datos/corpus_hotel/`. La tabla se conserva
como registro de los datos que había que confirmar con recepción.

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

### 16.3 Decisiones que estaban abiertas

| Decisión | Se resolvió | Cómo |
|---|---|---|
| Umbral de similitud | 0,62 | Separación medida entre preguntas cubiertas (0,42 y 0,53) y no cubiertas (0,70, 0,73 y 0,74), anotada en `servicio/cadena.py` |
| Modelo de embeddings y dimensión | `models/gemini-embedding-001` | Fijado en `src/indexar_corpus.py`; la dimensión la valida el propio índice al reconstruirlo |
| HTTP o FastAPI | Sí, con FastAPI y uvicorn | `servicio/main.py` responde en 8000 e `interfaz/main.py` en 8080 |
| Integración continua | No | Sigue fuera del repositorio; es la actividad A-15 de `TODO.md` |
| Reranking | No | Post-MVP: con el corpus actual, el umbral y `k=3` bastan |
| Memoria conversacional | No | Cada turno es independiente, como se planificó |

### 16.4 Backlog post-MVP

`medios_pago`, `transporte_aeropuerto`, `cancelacion`, `que_hacer_cerca`,
`servicios_adicionales`, widget embebible en la web, panel de edición de fichas,
métricas de deflexión, soporte multi-hotel, portugués.

### 16.5 Definition of Done, al cerrar

| Condición | Estado | Evidencia |
|---|---|---|
| Los 28 ficheros pasan el validador | No aplica | No hay 28 fichas ni validador: el corpus son 10 documentos de texto |
| `--rebuild` es idempotente | Cumplida | `python src/indexar_corpus.py --reconstruir` deja el mismo índice y los mismos identificadores |
| `pytest` verde sin red | Cumplida | 285 pasan y 3 se omiten sin clave, sin tráfico al modelo |
| Las 7 condiciones de §12 en venv limpio | Reescrita | `probar_en_frio.py` clona el repositorio y sigue el `README` paso a paso |
| Los 6 números de RNF medidos | Parcial | `docs/matriz_modelo.md`, `docs/medicion_modelo_real.md` y `docs/limites_metrica.md` |
| La ficha sin `[COMPLETAR]` en §1–§3 | Cumplida | `verificar_ficha_completa.py` 5 de 5 |
| Cada `.py` nuevo con ficha | Cumplida, con la decisión de la actividad A-03 | 70 fichas; los 19 scripts de evidencia se agrupan por familia en `docs/readmes/README.md` |
| `git status` sin `indice/` ni `.env` | Cumplida | `.gitignore` y `buscar_secretos.py` 5 de 5 |
| Tag `mvp-v0.1` creado | No | No hay ningún tag; la entrega se identifica por su commit |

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

