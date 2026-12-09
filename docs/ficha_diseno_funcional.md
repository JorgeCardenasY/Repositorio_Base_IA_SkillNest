# Ficha de Diseño Funcional

## 1. Problema de negocio
Hotel Amaru está ubicado en pleno centro de Arica, en calle Sotomayor 490, casi en esquina con Lynch, y a una cuadra de la peatonal 21 de Mayo. El hotel mantiene portal de reservas vía Booking.com, y de manera directa tanto para huéspedes walking, así como huéspedes corporativos, empresas y de distintas delegaciones que eligen la ciudad como destino.

Tiene una página web que incluye un motor de reservas, y contacto vía formulario, además de integrar un botón para comunicarse vía WhatsApp. Actualmente, esta comunicación es manejada por personal de recepción y de gerencia, lo que ha conllevado una carga significativa adicional toda vez que los huéspedes habituales y los potenciales nuevos intentan resolver dudas en relación al alojamiento a través de esta vía.

El hotel está en proceso de actualizar su página web, y se quiere aprovechar la oportunidad de dar respuesta inmediata a las dudas generales del alojamiento sin intervención del personal, y de derivar a recepción los casos de huéspedes habituales que necesitan resolver algo de su propia estadía. Se espera bajar la carga de consultas repetidas que hoy llegan a recepción y responder en segundos, dentro del mismo sitio, con la información operativa real del hotel.


## 2. Requerimientos y alcance (MVP)
### Requerimientos funcionales
- RF-01: Recibir una consulta escrita del huésped y devolver una respuesta junto con las fuentes del corpus que la respaldan.
- RF-02: Responder sobre habitaciones, tarifas, ubicación, horarios, restaurant y eventos con la información del corpus del hotel.
- RF-03: Citar en cada respuesta el documento del corpus del que sale el dato.
- RF-04: Cuando el corpus no cubre la pregunta, decirlo y derivar a recepción, sin inventar una respuesta.
- RF-05: Responder en español y en inglés.
- RF-06: Derivar a un huésped con reserva a la comunicación con recepción.
- RF-07: Consultar en el PMS real del hotel el estado de la reserva del huésped.
- RF-08: Panel web de métricas de uso para gerencia.

### Requerimientos no funcionales
- RNF-01: La consulta completa responde en menos de 8 s; la medición actual sobre 4 consultas reales promedia 5,8 s y no supera 6,9 s, registrada en registros_latencia_costo.jsonl.
- RNF-02: La recuperación mantiene precisión@3 de al menos 0,30 y recall@3 de al menos 0,90 sobre las 11 preguntas con respuesta en el corpus; la pregunta fuera de dominio se informa aparte y no cuenta como fallo. La medición actual con k=3 es 0,364 y 0,955.
- RNF-03: El servicio se levanta con un solo comando desde un equipo limpio, en 10 min o menos, y responde la primera consulta sin pasos manuales.

### Alcance
Imprescindible: RF-01, RF-02, RF-03, RF-04
Deseable: RF-05, RF-06
Fuera de alcance: RF-07 (necesita accesos y datos del PMS real, que el hotel no entrega), RF-08 (8 h ideales y 12 h reales: más que el MVP completo)

## 3. Arquitectura de la solución
El diagrama de la solución está en docs/diagrama_arquitectura.png: el corpus entra por la izquierda, se indexa una vez y cada consulta lo atraviesa hasta la respuesta con fuentes.

- Modelo: Gemini (MODELO=gemini-flash-latest en el .env) para generar y models/gemini-embedding-001 para los embeddings; sin modelo local ni ajuste fino.
- Corpus: 10 documentos propios en datos/corpus_hotel/, con front-matter que declara título, fuente y sección; son datos operativos del hotel que no están publicados en la web.
- Vector store: Chroma persistido en vectorstore/ (fuera de git, se reconstruye con src/indexar_corpus.py), con chunks de 320 caracteres y 40 de solape e id SHA-256 para que reindexar no duplique nada.
- Recuperación: src/recuperacion.py toma los k chunks más parecidos, numera el contexto y descarta las citas que el modelo inventa, para que la respuesta no afirme haber usado una fuente que no existe.
- Exposición: hoy app.py en línea de comandos; el MVP agrega un endpoint HTTP que llama a las mismas funciones de src/, sin duplicar lógica.
- Empaquetado: un contenedor que instala dependencias, monta el índice y levanta el servicio con un comando, siguiendo solo el README.

## 4. Criterios de aceptación

Cada criterio se comprueba al cerrar el hito que lo declara, sobre el corpus real de datos/corpus_hotel/ y con la respuesta visible, no con una impresión.

- CA-01 (RF-01): una petición POST /consulta con la pregunta "¿A qué hora puedo hacer el check-in?" responde 200 y el cuerpo trae el campo "respuesta" y el campo "fuentes".
- CA-02 (RF-02): la respuesta a esa misma pregunta contiene "15:00", que es el horario que declara datos/corpus_hotel/03_horarios.md.
- CA-03 (RF-03): la lista "fuentes" de esa respuesta incluye "03_horarios.md", que es el documento del que sale el dato.
- CA-04 (RF-04): ante la pregunta "¿Tienen servicio de traslado al aeropuerto?", que el corpus no cubre, la respuesta declara que no encuentra la información y no cita ninguna fuente recuperada. Caso negativo del alcance.
- CA-05 (RNF-01): en 10 consultas reales seguidas con el servicio levantado, al menos 9 terminan por debajo de 8 s, medido con el registro de latencia.
- CA-06 (RNF-02): python src/evaluacion_recuperacion.py --k 3 reporta precisión@3 de al menos 0,30 y recall@3 de al menos 0,90 sobre las 11 preguntas con respuesta en el corpus, con la pregunta fuera de dominio informada aparte como n/a.
- CA-07 (RNF-03): en un equipo limpio, siguiendo solo el README, el contenedor levanta y responde CA-01 en 10 min o menos, sin pasos manuales.

## 5. Plan de construcción por hitos

Horas disponibles: 20 h
Margen de imprevistos: 4 h

El plan usa las 16 h que quedan después del margen: 10 h de construcción, que es la línea "Presupuesto" de presupuesto_alcance.py, y 6 h de reserva para evaluación, documentación y ensayo. Los dos deseables (RF-05 y RF-06) no tienen hito: entran solo si sobra tiempo.

- H1 (3 h): servicio HTTP con el endpoint de consulta, que llama a las funciones de src/ sin duplicar lógica. Cubre: RF-01. Se comprueba con: CA-01.
- H2 (3 h): respuestas desde el índice persistido, con el umbral mínimo de similitud, la fuente citada y el caso de la pregunta que el corpus no cubre. Cubre: RF-02, RF-03, RF-04. Se comprueba con: CA-02, CA-03, CA-04.
- H3 (2 h): servicio empaquetado que levanta con un comando y queda documentado en el README. Cubre: RNF-03. Se comprueba con: CA-07.
- H4 (2 h): medición de latencia y costo por etapa sobre consultas reales. Cubre: RNF-01. Se comprueba con: CA-05.
- H5 (4 h): evaluación de la recuperación con las 12 preguntas etiquetadas y ajuste de k con los números a la vista. Cubre: RNF-02. Se comprueba con: CA-06.
- H6 (2 h): documentación de cierre y ensayo de la defensa, incluido el arranque en limpio. Cubre: RNF-03. Se comprueba con: CA-07.
