# Revisión del alcance

Revisor: Jorge Cárdenas Yañez (autorrevisión)
Fecha: 2026-12-08

Pauta aplicada: los cinco criterios de la revisión cruzada (problema, requerimientos, arquitectura, criterios de aceptación y plan por hitos). La ficha se leyó completa, con resumen_ficha.py al lado para no discutir los números a ojo.

- Hallazgo 1 (criterio 2): la ficha numera RF-05 como "responder en español y en inglés" y RF-07 como el PMS real, pero presupuesto_alcance.py numera esas mismas funcionalidades como RF-03 y RF-05. Son dos numeraciones para un solo proyecto.
  Decisión: aceptado. Cambio: el script toma los identificadores de la ficha (RF-05 idiomas, RF-06 derivación, RF-07 PMS, RF-08 panel) y el reparto de horas queda igual: 52,5 h pedidas contra 10 disponibles.

- Hallazgo 2 (criterio 4): CA-04 exigía que "fuentes" viniera vacía cuando el corpus no cubre la pregunta, pero src/recuperacion.py devuelve siempre los k chunks más parecidos y no aplica umbral de similitud: hoy ese criterio no se podría cumplir sin tocar el código.
  Decisión: aceptado. Cambio: CA-04 ahora exige que la respuesta declare que no encuentra la información y que no cite ninguna fuente recuperada, y H2 incorpora el umbral mínimo de similitud como trabajo del hito.

- Hallazgo 3 (criterio 2): RNF-02 decía "sobre las 12 preguntas etiquetadas", pero en src/evaluacion_recuperacion.py la pregunta fuera de dominio suma 0 en precisión (0 aciertos de 3) y se excluye del recall por no tener relevantes. Los dos promedios se calculaban sobre conjuntos distintos: 0,333 sobre 12 y 0,955 sobre 11.
  Decisión: aceptado. Cambio: RNF-02 y CA-06 fijan el conjunto en las 11 preguntas con respuesta en el corpus e informan la pregunta fuera de dominio aparte; la medición sobre ese conjunto es 0,364 de precisión y 0,955 de recall.

Acierto: la sección 3 nombra un componente del Módulo 2 detrás de cada decisión (indexar_corpus para el índice, recuperacion para las citas, el registro de latencia para las mediciones) y el diagrama coincide con el texto.

Nota sobre el método: la ficha se terminó el mismo día de esta revisión, así que no se cumple el día de espera que recomienda la lección 05 para una autorrevisión. Se declara aquí para que quien lea el registro sepa con qué distancia se hizo; los tres hallazgos se detectaron releyendo el código y los datos, no la memoria del proyecto.
