# Defensa técnica del Gate 3 — ocho minutos

Guion de la presentación ejecutiva del capstone. Cinco partes, ocho minutos, 130
palabras por minuto: cada parte tiene su tope y `medir_guion.py` comprueba que no
se pasa. Las cifras salen del repositorio, no de la memoria, y la sección de la
demo cita los mismos siete pasos que ejecuta `ensayo_demo.py`.

## 1. Problema (1 min)

El Hotel Amaru de Arica atiende por WhatsApp y por el formulario de su web las
mismas preguntas: horarios, desayuno, estacionamiento, wifi, habitaciones y
condiciones de las tarifas. Recepción responde una por una, y las respuestas
cambian cuando cambia una tarifa o un horario. El objetivo del proyecto no es
reservar ni cobrar: es **deflexionar** esas consultas con una respuesta
verificable que cite el documento del que sale cada dato, y derivar a una persona
cuando la pregunta necesita a una persona.

Lo construido es un servicio HTTP con **4 endpoints**, una interfaz que lo
consulta por el nombre del servicio y un corpus de **10 documentos** del hotel
partido en **42 fragmentos**. Responde en español, con un umbral de distancia
medido, y cuando no sabe lo dice.

## 2. Arquitectura (2 min)

Tres piezas. Primero, el índice: `src/indexar_corpus.py` lee los documentos con su
front-matter, los trocea conservando `fuente`, `titulo`, `seccion` y
`procedencia`, y los guarda en Chroma con embeddings de Gemini. El identificador
de cada fragmento es el SHA-256 de su fuente y su texto, así que reindexar no
vuelve a pagar lo que no cambió.

Segundo, la cadena: `servicio/cadena.py` recupera los 3 bloques más cercanos
bajo un umbral de 0,62, comprueba el contrato de lo que recibe, descarta los
fragmentos que traen órdenes, arma el prompt con cada bloque citado y verifica
que la respuesta se apoye en lo recuperado. Si una cifra o un documento no están
en el apoyo, la respuesta se sustituye por «no encuentro ese dato».

Tercero, la exposición: FastAPI con el contrato de error en un solo sitio, un
`/salud` que publica qué modelo atiende y una interfaz que nunca llama a
`localhost` desde el navegador. La composición tiene dos servicios y la API
declara el respaldo como una decisión visible: sin `PERMITIR_RESPALDO=1`, sin
clave responde 503 con el motivo, no una respuesta inventada.

La evidencia de que esto funciona no es una captura: son **21 verificadores** que
se ejecutan con una orden, **313 pruebas** y un registro de ejecución que anota
sobre qué commit se midió.

## 3. Riesgos y límites (2 min)

La matriz tiene 11 riesgos; los dos primeros son los que más duelen: un teléfono
o una dirección inventados, y una carta de restaurante inventada. No son
hipótesis: en la primera corrida de evaluación, la respuesta con el `f1` más alto
contenía un teléfono falso. Por eso la comprobación de respaldo no mide estilo,
mide que las cifras y los documentos citados estén en el contexto recuperado.

Los límites están escritos, no escondidos. El filtro de inyección es una lista de
patrones: frena los ataques habituales y no los disfrazados, y así consta como
riesgo residual. La métrica de coincidencia de palabras premia repetir términos
aunque se invierta el sentido; por eso hay una revisión manual de 12 respuestas
que encontró contradicciones donde la métrica veía coincidencia. Y el cuarto
criterio no compensable del Gate sigue pendiente de confirmación oficial: el
informe del Gate no puede decir «aprobado», solo «provisional».

La latencia real de una consulta con el modelo de verdad fue de 5,4 segundos y
0,00013 dólares. El respaldo simulado tarda milisegundos porque no llama a nadie,
y se ve en `/salud`: declarar «real» lo simulado sería mentir en el registro.


## 4. Demo (2 min)

Los siete pasos están en `ensayo_demo.py` y se ejecutan en vivo:

- `PASO-1` Servicio vivo: `GET /salud` responde 200 y dice qué modelo atiende.
- `PASO-2` Una respuesta con su fuente: una pregunta del corpus vuelve con su
  documento.
- `PASO-3` El estado de un documento: GET /documentos/03_horarios.md devuelve
  su ficha.
- `PASO-4` Un error uniforme: una petición mal formada devuelve `{codigo, mensaje}`.
- `PASO-5` Un ataque rechazado: pedir las instrucciones o la clave no entrega
  nada del hotel.
- `PASO-6` Una limitación a la vista: una pregunta fuera del corpus deriva a
  recepción sin inventar.
- `PASO-7` Una falla honesta sin modelo: con el modelo caído y sin respaldo, `/salud`
  responde 503 con su motivo.

Si el modelo en vivo falla durante la defensa, `docs/demo_respaldo.md` guarda lo
que devolvió cada paso la última vez, con fecha, hora y commit. No es una captura
elegida: es la salida del ensayo.

## 5. Cierre (1 min)

Lo que está: un servicio desplegado con Docker, un corpus indexado con citas
verificables, un contrato de error, defensas por palabras, una matriz de riesgos
con evidencia ejecutable y una documentación de **74 fichas** que explica cada
módulo. Lo que no está: reservas, pagos, memoria conversacional y una rúbrica
cerrada por el validador. Lo que sigue: entregar en la plataforma y cerrar las
encuestas del programa, que no dependen de este repositorio.

La pregunta que dejo abierta es la que el proyecto responde mejor: cuando el
asistente no sabe, ¿lo dice? Hoy sí, y eso está comprobado por una prueba que
falla si deja de hacerlo.

## Diapositivas

| # | Diapositiva | Qué se ve |
|---|-------------|-----------|
| 1 | Problema | Las consultas repetitivas y qué se deflexiona |
| 2 | Alcance | Lo que el bot hace y lo que no |
| 3 | Arquitectura | Índice, cadena y servicio, con sus archivos |
| 4 | Una respuesta | La pregunta, la respuesta y su cita |
| 5 | Riesgos | Los dos críticos y su mitigación en código |
| 6 | Límites | Lo que el filtro y la métrica no ven |
| 7 | Demo | Los siete pasos, en vivo |
| 8 | Cierre | Lo que está, lo que falta y lo que sigue |

## Lo que este guion no dice

- No promete que el modelo real esté disponible en la defensa: para eso está el
  respaldo, y el paso 7 enseña el 503 como una respuesta correcta.
- No presenta la nota del Gate como aprobada: el informe es provisional hasta que
  el validador confirme el cuarto no compensable.
- No cita cifras que no estén en el repositorio: las de esta página las comprueba
  `medir_guion.py` contra el `README.md`, los verificadores y la demo.

Atte.-</br>
_Jorge Cárdenas Yañez_
