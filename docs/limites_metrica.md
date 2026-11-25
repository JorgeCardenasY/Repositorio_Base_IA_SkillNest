# Límites de la métrica de evaluación

Corrida del 25-11-2026 sobre el dataset del chatbot del **Hotel Amaru**
(www.hotelamaru.cl, Rafael Sotomayor 490, Arica): 22 consultas de huéspedes,
f1 promedio 0.247.

## Qué mide

Cuenta cuántos tokens (palabras normalizadas: minúsculas y sin
puntuación) coinciden entre la referencia y la respuesta, respetando
repeticiones, y con eso calcula `precision` (coincidencias / tokens de
la respuesta), `cobertura` (coincidencias / tokens de la referencia) y
`f1` (media armónica de ambas). No comprueba si el dato es verdadero, ni
si el orden del discurso tiene sentido, ni si la negación es la correcta.

## Modos de falla conocidos

- **El puntaje más alto de la corrida es una negativa a responder.**
  "¿Cuántos tipos de habitación ofrece el hotel?" contesta "necesito que
  me indiques de qué establecimiento se trata": 18 tokens, f1 = 0.480.
  Es corta y repite los términos de la pregunta, así que gana. El techo
  de la escala premia no responder.

- **Un dato falso puntúa más que una respuesta correcta.** "¿En qué
  ciudad está el Hotel Amaru?" responde "Cusco, Perú" (f1 = 0.471) y
  "¿El Hotel Amaru está en Iquique?" responde "San Pedro de Atacama"
  (0.381); la única respuesta completa de la muestra, "Sí, todas las
  habitaciones cuentan con acceso a WiFi gratuito de alta velocidad",
  saca 0.353. Con el dataset anterior, de Python, este modo de falla no
  se pudo verificar porque no hubo ni un error: ahora sí.

- **La negación correcta con el dato equivocado se paga a medias.** El
  caso de Iquique acierta el "no" y falla la ciudad. Responder solo
  "No, el hotel está en Arica." habría dado 1.0; la respuesta real saca
  0.381. La métrica premia el token "no" lo mismo que el dato.

- **Los datos que no están en la web se responden con rangos
  inventados.** Check-in: "a partir de las 14:00 o 15:00" (0.195)
  cuando es desde las 15:00. Check-out: "entre las 11:00 y las 12:00"
  (0.200) cuando es hasta las 12:00. Esos dos f1 caen en el mismo tramo
  que un error factual declarado (aire acondicionado en la habitación
  estándar, 0.167): la métrica no separa "no lo sé" de "me lo inventé".

- **La verbosidad hunde la precisión.** "¿Qué servicios incluye una
  habitación superior?" recibe 414 tokens de catálogo genérico
  (albornoz, cafetera de cápsulas, turndown service) y ni una palabra
  sobre aire acondicionado o frigobar: f1 = 0.040 con cobertura 0.615.

- **La cobertura se infla con las palabras de la consulta.** "¿Cuál es
  el correo de ventas y reservas?" no responde (pide el nombre del
  hotel) y aun así marca cobertura 0.5, porque coinciden "correo",
  "ventas" y "reservas", que vienen de la propia pregunta.

- **El máximo se alcanza copiando la referencia.** En la corrida de
  Python el f1 más alto fue 0.960 reproduciendo la referencia palabra
  por palabra. Aquí el máximo bajó a 0.480, pero por el motivo inverso:
  la respuesta más corta y vacía. En ningún caso el número distingue
  comprensión de parecido textual.

## Muestra revisada

12 casos revisados a mano sobre 22 respuestas generadas el 25-11-2026
con `consultar_modelo` + `calcular_metricas` (modelo
`gemini-3.6-flash`). Selección: los **5 f1 más bajos** (0.040-0.143),
los **5 f1 más altos** (0.348-0.480) y **2 casos del medio** (0.195 y
0.200), que son los horarios de check-in y check-out, datos operativos
que el hotel no publica en su web. El registro completo, con la rúbrica
y una nota por caso, está en `docs/revision_manual.json`.

Composición del dataset: 5 preguntas con respuesta libre, 13 con
instrucción de una sola frase (6 de ellas sobre datos verificables:
dirección, ciudad, teléfono, correo, check-in y check-out) y 4 de sí/no.
Resultado de la revisión: **6/12 respuestas factualmente correctas,
1/12 completas y 4 contradicciones**. Los dos horarios y el aire
acondicionado de la estándar son errores verificables contra la ficha
del hotel; la ciudad y la dirección son directamente falsas, porque el
modelo confunde el Hotel Amaru de Arica con el de Cusco.

## Recomendación de uso

- Usar `f1` solo para **comparar la misma consulta y la misma
  referencia** entre versiones de `consultar_modelo` (por ejemplo, sin
  índice y con índice vectorial). Nunca comparar f1 entre consultas
  distintas: la longitud de la referencia y la verbosidad de la
  respuesta dominan el número.
- **No usar `f1` como criterio de corrección factual.** En esta corrida
  el f1 más alto es una no-respuesta y dos respuestas falsas superan a
  la única completa. Para eso están la revisión manual y, cuando exista
  el índice, la comparación contra la corrida con contexto recuperado.
- Revisar siempre a mano las referencias con datos verificables
  (dirección, teléfono, correo, horarios): son las que el modelo
  inventa con más seguridad y las que el f1 deja pasar.
- Este dataset es la **línea base sin RAG**: sirve para medir cuánto
  mejora la corrida con índice vectorial, no para aprobar el chatbot.
- Evitar referencias con identificadores (`sys.path`,
  `scikit-learn`): `limpiar_texto` elimina los caracteres que no son
  `\w` ni espacio, así que esos tokens se fusionan y nunca coinciden con
  la respuesta del modelo.
