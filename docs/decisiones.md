# Decisiones de arquitectura

Cada decisión dice qué se decidió, por qué, qué se descartó y qué cuesta. El
`README` las resume en su sección de decisiones; aquí está el detalle. Cuando el
precio de una decisión es una limitación, se cita por su identificador y se
puede leer entera en `docs/limitaciones.md`.

Un identificador no se reutiliza: si una decisión cambia, se marca
`reemplazada` y la que la sustituye toma el número siguiente.

## D-01 Gemini como único proveedor, sin modelo local

- **Estado:** vigente
- **Contexto:** El asistente responde sobre datos operativos del hotel y debe
  citar el documento del que sale el dato. No hay GPU, ni corpus de
  entrenamiento, ni horas para mantener dos caminos de inferencia.
- **Decisión:** Se genera con Gemini (MODELO=gemini-flash-latest) y se indexa
  con los embeddings de Gemini (models/gemini-embedding-001). No hay modelo
  local ni ajuste fino, y el mismo proveedor cubre las dos etapas.
- **Alternativas descartadas:** Un modelo local: exige infraestructura que el
  hotel no tiene y da peor español por el mismo esfuerzo. Ajuste fino: no hay
  corpus de entrenamiento ni forma de evaluarlo con las horas del MVP, y un
  modelo ajustado sin evaluación es una promesa sin evidencia.
- **Costo:** Todo depende de un proveedor y de su cuota: sin GEMINI_API_KEY no
  hay consultas (LIM-01), no hay respaldo contra otro proveedor, y como no hay
  paso de idioma la respuesta sale en español aunque la pregunta venga en
  inglés (LIM-06).

## D-02 Recuperación con umbral antes de generar

- **Estado:** vigente
- **Contexto:** Una pregunta fuera del corpus no debe responderse con el
  fragmento menos malo. CA-04 exige que el servicio diga que no encuentra la
  información en vez de inventar, y el modelo no es de fiar para decidirlo solo.
- **Decisión:** Los 10 documentos del corpus se indexan en Chroma una vez
  (chunks de 320 caracteres con 40 de solape e identificador SHA-256) y cada
  consulta recupera k fragmentos, descartando los que quedan por encima del
  umbral de distancia 0.62 en `servicio/cadena.py`. Si no sobrevive ninguno, la
  respuesta es `sin_fuentes` y deriva a recepción, sin llamar al modelo.
- **Alternativas descartadas:** Generar siempre con lo recuperado: convierte
  cualquier pregunta en una respuesta con fuente, que es exactamente lo que el
  hotel no quiere. Recuperar por palabras clave: no distingue el sentido de una
  pregunta y obliga a mantener listas de sinónimos a mano.
- **Costo:** El índice necesita la clave y se construye una vez, con cuota; el
  umbral es un número fijo, así que una paráfrasis legítima puede quedarse fuera
  y recibir `sin_fuentes`. El catálogo de `GET /documentos` dice el título y la
  sección de cada documento, no de qué habla, así que saber si una pregunta está
  cubierta exige abrir el corpus (LIM-02).

## D-03 Un contrato en cada borde y errores uniformes

- **Estado:** vigente
- **Contexto:** La pregunta del huésped no es de fiar y la cadena tiene varias
  piezas que pueden fallar. Quien consulta necesita un solo manejador de errores
  y no puede recibir de vuelta lo que escribió.
- **Decisión:** pydantic valida la entrada (pregunta de 1 a 500 caracteres) y
  cada componente valida lo que recibe y devuelve. Todos los errores del
  servicio tienen la forma `{codigo, mensaje}`, nombran el campo y nunca su
  valor; los registros guardan longitud y conteo de fuentes, no el texto.
- **Alternativas descartadas:** Validar solo en la ruta: una pieza defectuosa
  pasaría datos malos a la siguiente y el fallo aparecería lejos de su causa.
  Mensajes de error libres: cada ruta fallaría distinto y el cliente no podría
  depender de ninguno.
- **Costo:** Más código en cada borde, y los mensajes de pydantic salen en
  inglés. Además el contrato solo cubre lo que pasa por las rutas: el fallo de
  los embeddings ocurre antes y en otro hilo, así que sin clave `/consulta`
  responde 500 en texto plano y no con `{codigo, mensaje}` (LIM-01).

## D-04 Defensa en capas, no solo un prompt

- **Estado:** vigente
- **Contexto:** Un filtro único se evade y una instrucción en el prompt no
  obliga al modelo. La batería de ataques y las sondas muestran que cada capa
  por separado deja pasar algo.
- **Decisión:** Un filtro revisa la pregunta antes de recuperar, otro descarta
  los fragmentos del corpus que traen órdenes, y la salida se limpia y se
  contrasta con el contexto recuperado antes de devolverla. La respuesta que no
  se apoya en el corpus se descarta.
- **Alternativas descartadas:** Solo instrucciones en el prompt: el modelo puede
  ignorarlas y no hay forma de comprobarlo antes de responder. Solo un filtro de
  entrada: una orden escondida en un documento del corpus lo atraviesa sin
  tocarlo.
- **Costo:** Las reglas leen palabras y no ven lo que se les parece. Una orden
  disfrazada con guiones evade el filtro de entrada (LIM-03), una afirmación
  agregada sin cifras pasa la comprobación de fundamentación (LIM-04) y una
  cifra escrita con letras tampoco se detecta (LIM-05); las tres se cubren con
  revisión manual semanal.

## D-05 Dos contenedores: API e interfaz

- **Estado:** vigente
- **Contexto:** La interfaz web es una pieza de demostración para el navegador y
  no debe poder tocar el modelo ni ver la clave, que es el secreto del proyecto.
- **Decisión:** `api` e `interfaz` son dos servicios de `compose.yaml`, con
  imágenes separadas y la interfaz llamando a la API por el nombre del servicio
  en la red interna (`http://api:8000`). La interfaz arranca solo si la API está
  sana (`condition: service_healthy`).
- **Alternativas descartadas:** Una sola imagen con todo: la interfaz heredaría
  el acceso a la clave y un fallo en la página sería un fallo en el servicio.
  Servir la página desde la API: no ejercita la red entre contenedores, que es
  justo lo que la composición debe demostrar.
- **Costo:** Dos imágenes que construir y mantener (715 MB y 154 MB), y un
  arranque en cadena: si la API no llega a `healthy`, la interfaz no arranca y
  el navegador recibe un 502 sin más explicación que los registros.

## D-06 La documentación de la API se genera y se comprueba

- **Estado:** vigente
- **Contexto:** Un documento de endpoints escrito a mano se desactualiza en la
  primera unidad y nadie lo nota hasta que un lector lo sigue y falla.
- **Decisión:** `docs/api.md` se escribe ejecutando `ejemplos_api.py` contra el
  servicio (`generar_api_md.py`), y `python generar_api_md.py --comprobar` falla
  si el documento quedó viejo. Las respuestas del documento son reales, no
  copiadas a mano.
- **Alternativas descartadas:** Escribirlo a mano: es lo que ya falló una vez.
  Usar solo `/docs` de FastAPI: muestra el contrato, no los casos de ejemplo ni
  las respuestas de error que un lector necesita para integrarse.
- **Costo:** Cada operación nueva exige al menos un ejemplo ejecutable, y lo que
  no sale del contrato (los campos de `/salud`, por ejemplo) hay que escribirlo
  a mano en `ejemplos_api.py`; además los ejemplos gastan cuota real cada vez
  que se regenera el documento.

## D-07 Modelo simulado por omisión, y falla a la vista

- **Estado:** vigente
- **Contexto:** Las pruebas y las demostraciones del hotel no pueden depender de
  un servicio externo ni de la cuota, y un modelo caído no debe contestar con
  otro sin avisar a quien consulta.
- **Decisión:** MODELO_ACTIVO vale `simulado` por omisión y hace deterministas
  las pruebas. Con `real` y sin clave disponible el servicio responde 503, y el
  respaldo simulado solo actúa si alguien lo permite con `PERMITIR_RESPALDO=1`;
  `/salud` dice qué modelo atiende en cada momento.
- **Alternativas descartadas:** Caer siempre al simulado: oculta los fallos y
  entrega respuestas que nadie pidió. Exigir siempre el modelo real: impide
  ejecutar el proyecto, las pruebas y la prueba en frío sin clave.
- **Costo:** Quien pide el modelo real y no lo tiene recibe un error en vez de
  una respuesta, y el simulado no mide latencia ni costo reales: las cifras de
  RNF-01 salen de los scripts de medición, no del servicio HTTP.

## D-08 Configuración leída dentro de funciones

- **Estado:** vigente
- **Contexto:** El servicio debe arrancar sin clave para que `/docs` y `/salud`
  respondan en un equipo limpio y dentro de la imagen, y el fallo debe aparecer
  donde se usa la pieza que falta, no al importar un módulo.
- **Decisión:** `servicio/config.py` lee el entorno dentro de cada función
  (`entorno()`, `modelo_configurado()`, `clave_modelo()`, `modelo_pedido()`), así
  importar el servicio no exige ninguna variable y `/salud` puede informar `sin
  clave` sin fallar.
- **Alternativas descartadas:** Leer el entorno al importar: el servicio no
  arrancaría sin clave y `/salud` no podría decir qué falta. Un objeto de ajustes
  global: la misma dependencia al importar, con una indirección más que
  revisar.
- **Costo:** Cada lectura se repite en cada petición y no hay caché, y un cambio
  de variable se ve en la siguiente consulta sin reiniciar, lo que en producción
  puede sorprender a quien esperaba que `ENTORNO` solo cambiara al desplegar.
