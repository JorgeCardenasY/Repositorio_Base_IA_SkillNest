# Decisión de personalización: chatbot de huéspedes del Hotel Amaru

## 1. El problema

### 1.1 El problema del producto

Los huéspedes y potenciales huéspedes del Hotel Amaru consultan por WhatsApp y por el
formulario de la web dudas de alojamiento (habitaciones, tarifas rack, políticas y
servicios), y hoy las responde personal de recepción y de gerencia: RF-01, RF-02 (español e
inglés) y RF-03 (derivar a recepción cuando el huésped ya tiene reserva), según
`docs/ficha_diseno_funcional.md`.

### 1.2 El cambio de enfoque del proyecto y por qué se hace ahora

El proyecto pasa a ser, de forma explícita y en todo el repositorio, un **chatbot de
atención para el Hotel Amaru** (www.hotelamaru.cl). El producto ya estaba declarado así desde el Bloque 8
(`docs/decision-arquitectura.md`: «el proyecto propuesto es la construcción de un chatbot
para clientes de un hotel») y desde la ficha funcional; lo que no estaba alineado era el
material de trabajo. Hoy el repositorio evalúa un dominio distinto del que declara:

- `docs/revision_manual.json` (12 consultas) y `src/resultados_metricas.json` (22 consultas)
  son todas de Python: **0 de 34** preguntas tratan del hotel.
- `docs/ejemplos_tuning.jsonl` tiene 7 ejemplos del clasificador de errores del cliente,
  ninguno del dominio de alojamiento.
- No existe corpus documental del hotel: `vectorstore/` no está construido.

*(Actualización 25-11-2026: el primer punto ya está corregido —el conjunto de evaluación de
`U2.2-09` y su revisión manual son hoy las 22 consultas del hotel—; los otros dos siguen
abiertos hasta `U2.5-03` y `U2.5-09`.)*

Se elige este momento porque las tres entregas que consumirían ese corpus (`U2.5-09`,
`U2.5-12` y `U2.5-15`) siguen pendientes en la plataforma y no hay índice que reconstruir:
reorientar ahora no reescribe ninguna evidencia ya calificada.

Lo que **no** cambia: el stack (Gemini, con DeepSeek como comparación), el método de decisión
de cinco preguntas, la técnica elegida (RAG) y el enfoque por bloques. Lo que cambia es el
**dominio del corpus, del banco de prompts y del conjunto de evaluación**, que pasan del
ejemplo genérico al negocio real. Coste asumido: reindexar el corpus, reescribir el banco de
preguntas y rehacer la evaluación de recuperación con 12 preguntas de huéspedes; ese trabajo
recae en las lecciones pendientes de U2.5 (`U2.5-03`, `U2.5-09`, `U2.5-12` y `U2.5-15`), no en
esta entrega, que solo documenta la decisión.

## 2. Resultado del método de decisión

Corrida real de `recomendar_estrategia` (lección 06, reindentada con 4 espacios) sobre las
respuestas de este proyecto, con la evidencia que sustenta cada una:

| Clave | Valor | Evidencia (medida o fuente) |
|---|---|---|
| `informacion_cambia_seguido` | **True** | Tarifas rack, promociones y políticas de check-in y cancelación cambian por temporada: el corpus debe actualizarse al menos una vez al mes (RF-01). |
| `problema_de_formato_o_tono` | **False** | Medido sobre las 22 respuestas del hotel del 08-12-2026: **0 de 17** respuestas con instrucción de brevedad incumplen el formato (ni listas ni más de una frase), comprobado contando frases y marcas de markdown sobre las respuestas guardadas. Los fallos de la muestra son de contenido —teléfono y direcciones inventadas, contradicciones—, no de formato o tono: no hay 3/20 incumplimientos que contar. |
| `dataset_grande_y_de_calidad` | **False** | 7 ejemplos etiquetados en `docs/ejemplos_tuning.jsonl` (menos de 200, criterio de la lección), y son del clasificador de errores, no del chatbot del hotel. |
| `presupuesto_limitado_o_iterar_rapido` | **True** | MVP de curso con Gate 3 pendiente: como máximo 2 intentos de entrenamiento costeables, y el efecto de un cambio se necesita en menos de un día. |
| `necesita_multiples_variantes` | **True** | Dos flujos de comportamiento (huésped nuevo y huésped con reserva, RF-03) y dos idiomas (RF-02). |

Salida real de la corrida: `{'RAG': 5, 'Fine-tuning completo': 0, 'PEFT': 3}` → candidatas:
`['RAG']`.

**Puntaje: RAG 5 · PEFT 3 · Fine-tuning completo 0. Ganadora única: RAG.**

**Sensibilidad (no hay empate en ningún escenario):** si `problema_de_formato_o_tono` fuera
True, el puntaje sería RAG 5 · PEFT 5 · FT 1, con **empate RAG/PEFT** que la sección 3
resuelve igualmente a favor de RAG por coste de datos. Invirtiendo
`necesita_multiples_variantes` queda RAG 5 · PEFT 1; invirtiendo
`presupuesto_limitado_o_iterar_rapido` queda RAG 3 · PEFT 2. En los cuatro escenarios gana
RAG.

## 3. Técnica elegida y por qué

Elijo **RAG**. Al modelo no le falta capacidad de redactar: le falta información del hotel que
sea actual y verificable —la que tiene está memorizada, sin fuente ni fecha, y la corrida del
08-12-2026 lo enseña en la misma muestra: acierta el check-in del hotel real e inventa su
dirección y su teléfono—. RAG resuelve exactamente eso (RF-01), permite citar la fuente de
cada tarifa o política —obligación de la lección de citas, y riesgo comercial si se inventa un
precio— y se actualiza reindexando, en minutos, cuando cambia el tarifario.

Descarto **fine-tuning completo**: exige 200 ejemplos etiquetados y hay 7 (faltan 193, unos
16,1 h de etiquetado a 5 minutos por ejemplo), no hay presupuesto para 2 intentos de
entrenamiento, y el conocimiento del producto cambiaría igual al cambiar las tarifas.

Descarto **PEFT**: comparte el problema de datos (193 ejemplos por etiquetar) y un adapter
entrenado hoy quedaría desactualizado en cuanto cambie el tarifario; su ventaja —fijar formato
o tono— no está medida en este proyecto (`problema_de_formato_o_tono` = False).

**Si el método hubiera dado empate RAG/PEFT**, lo resolvería igualmente a favor de RAG por
coste: PEFT necesita 200 ejemplos que hoy no existen (16,1 h de etiquetado por intento),
mientras que RAG necesita 12 ficheros de corpus que el hotel ya tiene en papel. El desempate no
lo decide el puntaje, lo decide el coste real de datos.

El cambio de enfoque **refuerza** esta elección: con el corpus del hotel como fuente de verdad,
RAG deja de ser un ejercicio y pasa a ser la pieza que responde RF-01 y RF-02.

## 4. Qué necesitarías para ejecutarla

**Corpus por indexar:** 0 de 12 ficheros. Hacen falta 6 temas con su versión en español e
inglés (RF-02): habitaciones, tarifas rack, políticas de check-in, check-out y cancelación,
servicios e instalaciones, ubicación y transporte, y FAQ de huéspedes. Con fragmentos de unos
500 tokens son aproximadamente 200 chunks, es decir unas 200 llamadas de embedding, sin
generación de texto.

**Dependencias del índice:** `chromadb 1.5.9` y `langchain-chroma 1.2.0` están instaladas en el
venv y fijadas en `requirements.txt` (commit `c59ce36`, que pertenece a `U2.5-03`), junto con
`langchain-text-splitters 1.3.0`; el árbol de `langchain` quedó declarado completo, cosa que el
fichero no hacía aunque los paquetes estuvieran en uso. El `pip freeze` subió `numpy` a 2.5.5 y
`pydantic` a 2.14.4; las 24 pruebas siguen en verde con esas versiones.

**Evaluación por rehacer:** 0 de 12 preguntas reales de huéspedes: `U2.5-12` pide entre 8 y 15,
así que el banco será de 12 (6 en español y 6 en inglés, RF-02), con los ids relevantes
etiquetados a mano antes de correr el retriever. El banco se escribe dentro de
`evaluacion_recuperacion.py`, que es donde la actividad lo pide.

**Evaluación de generación ya realineada (dos corridas):** el instrumento de `U2.2-09` no
cambió —las funciones de conteo, el guardrail de 20 casos y las cuatro pruebas siguen
intactas—, pero su dominio sí: `src/contar_coincidencias.py` pasó de 22 consultas de Python a 22
consultas de huéspedes del Hotel Amaru. La primera corrida con ese dominio, del 25-11-2026, usó
consultas que no nombraban la ciudad y dio f1 promedio 0.247; la segunda, del 08-12-2026,
desambigua cada consulta con «Hotel Amaru de Arica», corrige dos erratas del enunciado y da
**0.329**, con `docs/revision_manual.json` rehecho sobre las respuestas nuevas (7/12 correctas,
6/12 completas, 5 contradicciones, frente a 6/12, 1/12 y 4 de la anterior). Es una versión
regenerada de la evidencia que ya estaba calificada, no un cambio de criterio de evaluación.

El ancla cambia el diagnóstico: los horarios que la primera corrida aproximaba («14:00 o 15:00»,
«entre las 11:00 y las 12:00») ahora se aciertan (15:00 con early check-in bajo consulta, y
12:00). El fallo de la primera corrida era de **desambiguación de entidad** —el modelo confundía
el Amaru de Arica con la cadena de Cusco— y no de desconocimiento, así que lo que RAG aporta aquí
es trazabilidad y datos que cambian (tarifas, disponibilidad, políticas), no suplir un dato que
el modelo no tiene. Los límites de la métrica que la corrida deja medidos están en
`docs/limites_metrica.md`: el f1 más alto es un teléfono inventado (0.583), la contradicción «está
en Iquique» (0.444) supera a tres respuestas correctas, la misma corrida da dos direcciones
incompatibles y la respuesta más completa de la muestra saca 0.109. Ese es el punto de
comparación contra el que se medirá la corrida con índice vectorial.

**Si en el futuro se quisiera PEFT:** faltan 193 ejemplos etiquetados del dominio del hotel
(unos 16,1 h a 5 minutos cada uno), más los intentos de entrenamiento.

**Fuera de esta entrega:** nada de esto se implementa aquí; esta entrega solo documenta la
decisión. La reindexación y la nueva evaluación corresponden a las lecciones pendientes de
U2.5.
