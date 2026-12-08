# Límites de la métrica de evaluación

Corrida del 08-12-2026 sobre el dataset del chatbot del **Hotel Amaru**
(www.hotelamaru.cl, Rafael Sotomayor 490, Arica): 22 consultas de huéspedes,
f1 promedio **0.329**. Es la segunda corrida del mismo instrumento: la del
25-11-2026, con las consultas sin desambiguar, dio 0.247.

## Qué mide

Cuenta cuántos tokens (palabras normalizadas: minúsculas y sin
puntuación) coinciden entre la referencia y la respuesta, respetando
repeticiones, y con eso calcula `precision` (coincidencias / tokens de
la respuesta), `cobertura` (coincidencias / tokens de la referencia) y
`f1` (media armónica de ambas). No comprueba si el dato es verdadero, ni
si el orden del discurso tiene sentido, ni si la negación es la correcta.

## Modos de falla conocidos

- **El puntaje más alto de la corrida es un dato inventado.** "¿Cuál es
  el teléfono de reservas del Hotel Amaru de Arica?" responde "+56 58 225
  2122" cuando la ficha dice +56 58 2 224444: f1 = 0.583. Comparte
  "teléfono", "reservas", "hotel", "amaru" y "arica" con la referencia
  y por eso gana. Quien marque ese número no llega a reservas.

- **La contradicción directa puntúa más que las respuestas correctas.**
  "¿El Hotel Amaru está en Iquique?" contesta "Sí, el Hotel Amaru está
  ubicado en la ciudad de Iquique" (f1 = 0.444), por encima del check-out
  correcto (0.240), de la estándar sin aire acondicionado (0.333) y del
  correo (0.353). Responder "No, el hotel está en Arica." habría dado
  1.0. El f1 premia repetir "hotel amaru está", no acertar.

- **La respuesta más completa de la muestra saca 0.109.** La habitación
  superior acierta los cinco elementos de la referencia —aire
  acondicionado, frigobar, baño privado, WiFi y TV cable— dentro de 245
  palabras de catálogo inventado (cama king size, secador, tina,
  desayuno buffet): cobertura 1.000 y precisión 0.058. La métrica castiga
  la verborrea con más dureza que el error.

- **La misma corrida da dos direcciones incompatibles.** "¿Dónde está
  ubicado?" devuelve "General Velásquez 724" (0.230) y "¿En qué
  dirección está?" devuelve "General Manuel Baquedano 147" (0.333). Dos
  formulaciones equivalentes, dos respuestas que no pueden ser ciertas a
  la vez y ninguna es Rafael Sotomayor 490; en la prueba previa la misma
  pregunta dio "Baquedano 441". Tres invenciones distintas para un dato
  único: el modelo no recupera, produce lo plausible.

- **El enunciado regala tokens que el f1 cobra.** Al desambiguar las
  consultas con "de Arica", el token "arica" viaja en la pregunta. En
  ciudad el f1 sube de 0.471 a 0.556, pero recalculado sin "arica" es
  0.500 en las dos versiones: el número se movió por el token regalado,
  no por el acierto. En una prueba previa de tres casos (ciudad,
  dirección y check-in, con y sin ancla) dirección va al revés: el f1
  sube de 0.286 a 0.303 mientras el f1 neto baja de 0.296 a 0.267.

- **El ancla reencuadra el diagnóstico: el fallo era de entidad, no de
  recuperación.** Con la consulta desambiguada el modelo acierta los dos
  datos operativos que el hotel no publica en su web: check-in "a partir
  de las 15:00 y sí early check-in sujeto a disponibilidad" (0.372) y
  check-out "hasta las 12:00" (0.240). Sin ancla los aproximaba ("14:00
  o 15:00", "entre las 11:00 y las 12:00"). El modelo tenía memorizado
  el hotel y fallaba al identificar cuál "Amaru" era, porque la marca se
  repite en la cadena de Cusco. RAG se justifica por auditabilidad y por
  los datos que cambian (tarifas, disponibilidad, políticas), no porque
  el modelo no pueda saber el horario.

- **La cobertura se infla con las palabras de la consulta.** El correo
  respondido es "reservas@hotelamaru.cl", falso (la ficha dice
  ventasyreservas@hotelamaru.cl), y aun así saca 0.353 porque coinciden
  "correo", "ventas", "reservas" y "hotel", que vienen del enunciado.

- **El máximo histórico se alcanza copiando la referencia.** En la
  corrida de Python el f1 más alto fue 0.960 reproduciendo la referencia
  palabra por palabra. Aquí el máximo es 0.583, pero es un teléfono
  inventado. En ningún caso el número distingue comprensión de parecido
  textual.

## Muestra revisada

12 casos revisados a mano sobre 22 respuestas generadas el 08-12-2026 con
`consultar_modelo` + `calcular_metricas` (modelo `gemini-3.6-flash`).
Selección: los **5 f1 más bajos** (0.044-0.200), los **5 f1 más altos**
(0.444-0.583) y **2 casos del medio** (0.372 y 0.240), que son los
horarios de check-in y check-out, datos operativos que el hotel no
publica en su web. El registro completo, con la rúbrica y una nota por
caso, está en `docs/revision_manual.json`.

Composición del dataset: 5 preguntas con respuesta libre, 13 con
instrucción de una sola frase (6 de ellas sobre datos verificables:
dirección, ciudad, teléfono, correo, check-in y check-out) y 4 de sí/no.

Resultado de la revisión: **7/12 respuestas factualmente correctas,
6/12 completas y 5 contradicciones**. Las cinco contradicciones son el
teléfono inventado, la negación de que exista restaurant, la lista de
tipos con "matrimonial", el recuento de cuatro tipos con enumeración
falsa y "Sí, está en Iquique". La corrida sin desambiguar daba 6/12
correctas, 1/12 completas y 4 contradicciones: el ancla mejora la
completitud y deja a la vista que lo que falla ya no es el conocimiento
del hotel, sino la invención de identificadores (dirección, teléfono,
correo) y la contradicción lógica.

## Recomendación de uso

- Usar `f1` solo para **comparar la misma consulta y la misma
  referencia** entre versiones de `consultar_modelo` (por ejemplo, sin
  índice y con índice vectorial). Nunca comparar f1 entre consultas
  distintas: la longitud de la referencia y la verbosidad de la
  respuesta dominan el número.
- **No usar `f1` como criterio de corrección factual.** En esta corrida
  el f1 más alto es un teléfono inventado y la contradicción "está en
  Iquique" supera a tres respuestas correctas. Para eso están la revisión
  manual y, cuando exista el índice, la comparación contra la corrida con
  contexto recuperado.
- **Descontar el eco del enunciado.** Si la consulta nombra el dato (por
  ejemplo "de Arica"), calcular también el f1 tras quitar de la
  referencia y de la respuesta los tokens que aparecen en la consulta:
  en esta muestra la diferencia llega a 0.036 puntos en dirección.
- Revisar siempre a mano las referencias con datos verificables
  (dirección, teléfono, correo, horarios): son las que el modelo inventa
  con más seguridad y las que el f1 deja pasar.
- Este dataset es la **línea base sin RAG**: sirve para medir cuánto
  mejora la corrida con índice vectorial, no para aprobar el chatbot.
- Evitar referencias con identificadores (`sys.path`,
  `scikit-learn`): `limpiar_texto` elimina los caracteres que no son
  `\w` ni espacio, así que esos tokens se fusionan y nunca coinciden con
  la respuesta del modelo.
