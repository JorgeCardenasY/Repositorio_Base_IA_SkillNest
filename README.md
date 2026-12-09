# README del repositorio base — Especialización en Desarrollo con IA Generativa (Accenture)

## Qué hace

El presente es la documentación general para acceder al proyecto hasta su estado actual. Es relevante mencionar que se espera que sea la misma estructura inicial, la cual se debiera ir nutriendo bloque a bloque, hasta llegar a la aplicación completa a entregar en el Gate 3.

> Es relevante mencionar que, además de las indicaciones específicas de Google Gemini que se han dado durante la capacitación, he implementado parte del ejercicio utilizando la API de DeepSeek para comparativas para simular casos reales de uso de mi quehacer laboral.

## Estado


Repositorio **operativo en local**, con el Gate 3 documentado: el informe está en [`docs/gate3.md`](docs/gate3.md) y el ensayo de la demo en [`docs/demo_respaldo.md`](docs/demo_respaldo.md). Última verificación registrada en la bitácora: **09/12/2026**.

| Área | Estado | Evidencia |
|---|---|---|
| Consulta a Gemini | ✅ Operativa | `src/consulta.py` |
| Costo y latencia | ✅ Operativos | `src/consulta_y_consumo.py`, `src/consumir_gemini.py` |
| Consistencia | 🟡 Implementada; última corrida: `HotelAmaru` 3/3 y `HotelSpaLasTaguas` 1/3 | `prompts/registro.json` |
| Comparativas Gemini/DeepSeek | ✅ Operativas | `src/comparativa_pricing_hotel.py`, `src/comparativa_pricing_img.py` |
| Documentación por fichero | ✅ 74 fichas | `docs/readmes/` |
| Indexación del corpus | ✅ 42 chunks con embeddings reales | `src/indexar_corpus.py` |
| Recuperación y citas | ✅ Operativa: contexto numerado y cita `[n]` | `src/recuperacion.py` |
| Evaluación de la recuperación | ✅ precision 0.333 / recall 0.955 con k=3 | `resultados_evaluacion.txt` |
| Latencia y costo del flujo RAG | ✅ Medidos con tokens reales por etapa | `registros_latencia_costo.jsonl` |
| Servicio HTTP | ✅ Cuatro endpoints FastAPI, con umbral y errores unificados | `servicio/main.py` |
| Pruebas automatizadas | ✅ 316 casos en pytest (313 pasan y 3 se omiten sin clave) | `src/test_*.py`, `tests/test_api.py`, `tests/parciales/` |
| Registro de pruebas del servicio | ✅ 15 de 15 casos cumplidos | `docs/registro_pruebas.md` |
| Decisiones y limitaciones | ✅ 8 decisiones y 6 limitaciones; 7 de 7 reglas | `docs/decisiones.md`, `docs/limitaciones.md`, `verificar_decisiones.py` |
| Imagen de la API | ✅ 7 de 7 reglas del Dockerfile y 6 de 6 de la imagen | `Dockerfile` |
| Composición de servicios | ✅ API e interfaz en `healthy`; 7 de 7 del stack | `compose.yaml` |
| Secretos fuera de la imagen | ✅ 5 de 5 comprobaciones | `buscar_secretos.py` |
| Entrega completa | ✅ 7 de 7 comprobaciones | `verificar_entrega.py` |
| README técnico | ✅ 8 de 8 reglas y 5 de 5 pasos del clon limpio | `verificar_readme.py`, `probar_en_frio.py` |


Pendiente además: integración continua y empaquetado. Las limitaciones y fallos conocidos se detallan en [Problemas frecuentes](#problemas-frecuentes).



## Requisitos

Para ejecutar la solución como se documenta aquí, con contenedores:

- Docker con Compose. Comprueba con `docker compose version`.
- Los puertos **8000** y **8080** libres en tu equipo.

Para trabajar el código en tu equipo, además:

1. Instalar git y un IDE acorde a tu sistema operativo.
2. Obtén una llave de Google Gemini en https://aistudio.google.com/api-keys. Para las comparativas también necesitas una de DeepSeek: https://platform.deepseek.com/api_keys.
3. Python 3.11 o superior: es la misma versión que usa la imagen del servicio.

## Puesta en marcha de cero a consulta

El recorrido completo, en orden, desde un equipo recién preparado hasta una
respuesta con sus fuentes. Cada paso dice qué se ejecuta y qué debe aparecer;
el detalle de cada tema queda en las secciones siguientes.

**1. Comprueba Docker y que los puertos estén libres.**

```bash
docker compose version
ss -ltn | grep -E ':(8000|8080)\b' || echo 'libres'
```

El primer comando imprime la versión de Compose; el segundo no debe listar
nada. Si el 8000 o el 8080 aparecen ocupados, detén lo que los usa antes de
seguir. En macOS `ss` no existe: usa `lsof -nP -iTCP:8000 -iTCP:8080`.

**2. Trae el código.**

```bash
git clone https://github.com/JorgeCardenasY/Repositorio_Base_IA_SkillNest.git
cd Repositorio_Base_IA_SkillNest
```

**3. Crea y activa el entorno virtual.**

```bash
python -m venv venv
source venv/bin/activate
```

En Windows: `.\venv\Scripts\Activate.ps1` en PowerShell, o
`venv\Scripts\activate.bat` en CMD.

**4. Instala las dependencias.**

```bash
pip install -r requirements-dev.txt
```

`requirements-dev.txt` trae lo que la imagen no necesita: `pytest`, el cliente
HTTP de los verificadores y la demo de `app.py`.

**5. Crea la configuración y pon tu clave.**

```bash
cp .env.example .env
```

Abre `.env` y completa la llave de Google AI Studio. Sin clave el servicio
arranca igual: `/salud` informa `sin clave` y la consulta falla por ese motivo,
como se explica en problemas frecuentes. `MODELO_ACTIVO` viene en `simulado`,
que no gasta cuota; con `real` responde el modelo de Gemini.

**6. Levanta los dos servicios.**

```bash
docker compose up -d --build
```

La primera vez construye las dos imágenes e indexa el corpus: 42 chunks cuyos
embeddings se pagan una sola vez y quedan en el volumen `indice`. Los arranques
siguientes reutilizan ese índice.

**7. Espera a que los dos estén sanos.**

```bash
docker compose ps
curl http://127.0.0.1:8000/salud
```

Las dos filas deben decir `healthy`, y `/salud` debe responder `estado ok` con
el entorno y si hay clave. La interfaz no arranca hasta que la API está sana,
así que si la interfaz tarda unos segundos más es lo esperado.

**8. Haz una pregunta.**

```bash
curl -X POST http://127.0.0.1:8000/consulta \
     -H 'Content-Type: application/json' \
     -d '{"pregunta": "¿Hasta qué hora es el check-out?"}'
```

Debe responder 200 con la respuesta y sus fuentes; con el índice que ya trae el
volumen, esa pregunta concreta contesta que el check-out es hasta las 12:00 y
cita `datos/corpus_hotel/03_horarios.md`. En el navegador, el formulario está en
http://127.0.0.1:8080 y la documentación de las cuatro rutas en
http://127.0.0.1:8000/docs.

**9. Ejecuta las pruebas.**

```bash
python -m pytest -q
```

**10. Apaga cuando termines.**

```bash
docker compose down
```

El volumen `indice` se conserva entre arranques; con `docker compose down -v` se
borra también, y el siguiente arranque vuelve a pagar los 42 embeddings.

| Si algo no sale | Dónde está la respuesta |
|---|---|
| El puerto está ocupado o un contenedor no queda sano | [Problemas frecuentes](#problemas-frecuentes) |
| No hay clave y la consulta falla | [Problemas frecuentes](#problemas-frecuentes) |
| Quieres arrancar sin contenedores, para tocar el código | [Arrancar sin Docker](#arrancar-sin-docker) |
| Quieres saber qué cuesta cada script | [Scripts y costo](#scripts-y-costo-en-consultas) |


## Cómo empezar (instalación)

3. Luego, clona este repositorio en tu máquina utilizando el comando bash/Terminal:

   ```bash
   git clone https://github.com/JorgeCardenasY/Repositorio_Base_IA_SkillNest.git
   ```

4. Crea tu entorno virtual de Python y actívalo:

   ```bash
   python -m venv venv
   ```

   - Windows (PowerShell): `.\venv\Scripts\Activate.ps1`
   - Windows (CMD): `venv\Scripts\activate.bat`
   - Linux/macOS: `source venv/bin/activate`

5. Instala las dependencias del proyecto:

   ```bash
   pip install -r requirements-dev.txt
   ```

   `requirements.txt` es lo que instala la imagen de la API; `requirements-dev.txt`
   agrega lo que solo se usa en tu equipo: `pytest`, el cliente HTTP de los
   verificadores y la demo de `app.py`.

## Configuración

6. Copia `.env.example` a un fichero nuevo llamado `.env`:

   ```bash
   cp .env.example .env
   ```

   En PowerShell: `Copy-Item .env.example .env`. Ese archivo no se sube a git
   (está en `.gitignore`) ni entra en la imagen (está en `.dockerignore`).

7. Completa los valores en `.env`. Las tres primeras son las que lee el
   contenedor de la API:

| Variable | Tipo | De dónde sale | Si falta o queda vacía |
|---|---|---|---|
| `GEMINI_API_KEY` | Secreto | https://aistudio.google.com/api-keys | El servicio arranca igual y `/salud` informa `sin clave`; con `MODELO_ACTIVO=real` hace falta o el respaldo debe estar permitido |
| `ENTORNO` | Configuración | Tú lo eliges: `desarrollo` o `produccion` | Vale `desarrollo` |
| `MODELO` | Configuración | Nombre del modelo de Gemini | Vale `gemini-flash-latest` |
| `MODELO_ACTIVO` | Configuración | `simulado` (por omisión) o `real` | `simulado`: no gasta cuota |
| `PERMITIR_RESPALDO` | Configuración | `1` permite el respaldo si el modelo real no está | `0`: falla a la vista con 503 |
| `MODELO_CAIDO` | Configuración | `1` simula que el proveedor no responde (cuota agotada) | `0`: el proveedor se considera disponible |
| `API_URL` | Configuración | La fija `compose.yaml` para la interfaz: `http://api:8000` | Vale `http://api:8000`; nunca `localhost` entre contenedores |
| `DEEPSEEK_API_KEY` | Secreto | https://platform.deepseek.com/api_keys | Solo afecta a las comparativas de costo |

   Las demás (`modelo_DS_Pro`, `modelo_DS_Flash`, `modelo`) son etiquetas de las
   comparativas y no las lee el servicio.

## Cómo arrancar

8. Con Docker en marcha y los puertos libres, desde la raíz del repositorio:

   ```bash
   docker compose up -d --build
   ```

   La composición de `compose.yaml` levanta dos servicios: la API del hotel y una
   interfaz web mínima que la consulta. La primera vez se construyen las dos
   imágenes y el contenedor de la API indexa el corpus (42 embeddings); las
   siguientes veces reutiliza el índice guardado en el volumen `indice`.

   Cuando termine, `docker compose ps` debe mostrar los dos servicios en
   `healthy`, y quedan disponibles en:

| Servicio | Dirección | Qué es |
|---|---|---|
| `api` | http://127.0.0.1:8000/docs | La API del hotel, con su documentación |
| `interfaz` | http://127.0.0.1:8080 | La interfaz web mínima, para probarla desde el navegador |

### Arrancar sin Docker

Para trabajar el código, para la prueba en frío y para todo lo que no necesita
contenedores: con el entorno de la instalación activo y el puerto libre
(`docker compose down` si la solución está levantada).

```bash
python -m uvicorn servicio.main:app --port 8000
```

Queda en http://127.0.0.1:8000/docs con las cuatro rutas. Sin `GEMINI_API_KEY`
arranca igual: `/salud` informa `sin clave` y `/consulta` responde el fallo que
se explica en problemas frecuentes, porque los embeddings de la recuperación
necesitan la clave.

## Cómo comprobar que funciona

Paso a paso, y qué debe aparecer en cada uno:

1. `docker compose ps` muestra `api` e `interfaz` con estado `healthy`.
2. `curl http://127.0.0.1:8000/salud` responde `{"estado":"ok",...}` e informa
   el `entorno` y si hay clave (`modelo`), nunca la clave.
3. Abre http://127.0.0.1:8080, escribe una pregunta del corpus y pulsa
   Preguntar: debe aparecer la respuesta con sus fuentes.
4. Los verificadores de la unidad, en este orden y desde la raíz:

   ```bash
   python verificar_dockerfile.py                  # 7 de 7 reglas cumplidas
   python verificar_dockerfile.py interfaz/Dockerfile
   python buscar_secretos.py hotel-amaru/api:0.1   # 5 de 5 comprobaciones cumplidas
   python verificar_imagen.py                      # 6 de 6, sobre la imagen sola
   python verificar_stack.py                       # 7 de 7, sobre la composición
   python verificar_entrega.py                     # 7 de 7, sobre la entrega completa
   ```

   `verificar_stack.py` levanta la composición, ejecuta los casos de `casos.py`
   contra la API y la apaga al terminar. `verificar_imagen.py` hace lo mismo con
   un solo contenedor de la imagen, en el puerto 8099. Los dos gastan cuota.

5. El registro de la revisión de un par está en
   [`docs/verificacion_cruzada.md`](docs/verificacion_cruzada.md).

## Cómo detener

9. Apaga todo y elimina contenedores y red:

   ```bash
   docker compose down
   ```

   El volumen `indice` se conserva, así que el próximo arranque no vuelve a
   indexar. Para borrarlo también y empezar de cero:
   `docker compose down -v`.

## Scripts y costo en consultas

7. Ejecuta el script que quieras probar:

   | Comando | Qué hace | Consultas reales |
   |---|---|---|
   | `python src/consulta.py` | Una consulta con respuesta JSON | 1 |
   | `python src/cliente_reintento.py` | Una consulta con reintentos y backoff | 1 (hasta 3 si hay 429) |
   | `python src/cliente_reintento_rate_limit.py` | 10 consultas iguales seguidas para provocar el 429 | 10 (hasta 30 si hay 429) |
   | `python src/consulta_y_consumo.py` | Ejemplo mínimo de envío y costo | 1 |
   | `python src/consumir_gemini.py` | Latencia promedio y costo | 4 |
   | `python src/consistencia.py` | 3 intentos por prompt (2 prompts) | 6 |
   | `python src/comparativa_pricing_hotel.py` | Gemini vs DeepSeek, texto | 3 |
   | `python src/comparativa_pricing_img.py imgs/patente1.jpg` | Gemini vs DeepSeek, imagen | 3 |
   | `python src/cliente.py` | Cliente modular: una consulta con reintentos, costo y texto | 1 (hasta 3 si hay 429) |
   | `python src/pipeline.py` | Limpieza, tokenización y conteo de palabras | 0 |
   | `python src/pipeline_2.py` | Coincidencia entre dos textos procesados | 0 |
   | `python src/indexar_corpus.py` | Indexa y persiste el corpus del hotel en `vectorstore/` | 42 embeddings |
   | `python src/recuperacion.py` | Recupera para dos preguntas y muestra el prompt con sus citas | 2 embeddings |
   | `python src/evaluacion_recuperacion.py` | precision@k y recall@k sobre 12 preguntas del corpus | 24 embeddings |
   | `python src/registro_rag.py` | Latencia por etapa, tokens y costo de 4 consultas completas | 4 embeddings + 4 generaciones |
   | `uvicorn servicio.main:app --reload` | Levanta el servicio HTTP del hotel (documentado en `/docs`) | 0 |
   | `python verificar_servicio.py` | Seis comprobaciones: `/docs`, descripciones y CA-01 a CA-04 | 2 embeddings + 1 generación |
   | `python cliente_externo.py` | Los 15 casos de `casos.py` contra el servicio en marcha | 2 embeddings + 1 generación |
   | `python registrar_pruebas.py` | Lo anterior, y escribe `docs/registro_pruebas.md` | 2 embeddings + 1 generación |
   | `docker compose up -d --build` | Levanta la API y la interfaz en contenedores (`8000` y `8080`) | 42 embeddings la primera vez |
   | `python verificar_dockerfile.py` | Las siete reglas del Dockerfile; acepta la ruta de otro Dockerfile | 0 |
   | `python buscar_secretos.py hotel-amaru/api:0.1` | Cinco comprobaciones de secretos, en el repositorio y en la imagen | 0 |
   | `python verificar_imagen.py` | Seis comprobaciones sobre la imagen sola, en el puerto `8099` | 42 embeddings la primera vez + 15 casos |
   | `python verificar_stack.py` | Siete comprobaciones sobre la composición; la levanta y la apaga | 42 embeddings la primera vez + 15 casos |
   | `python verificar_entrega.py` | Siete comprobaciones sobre la entrega completa | 0 |
   | `python app.py` | Prueba con `cowsay` | 0 |

   La suite de pruebas (`src/test_*.py` y `tests/test_api.py`) no hace consultas reales: ver [Pruebas automatizadas](#pruebas-automatizadas).

## El servicio HTTP

`servicio/` expone la funcionalidad del hotel con FastAPI en cuatro rutas: `GET /salud`, `POST /consulta`, `GET /documentos` y `GET /documentos/{nombre}`. La lógica RAG sigue en `src/`; el servicio solo la envuelve, aplica un umbral de similitud antes de generar y unifica los errores en `{codigo, mensaje}`. `GET /salud` responde `estado`, `entorno` y `modelo` (`configurado` o `sin clave`), nunca la clave: el servicio arranca sin ella y la lectura del entorno vive en `servicio/config.py`.

```bash
uvicorn servicio.main:app --reload                 # desde la raíz, no desde servicio/
python cliente_externo.py                          # 15 de 15 casos, por HTTP real
python verificar_servicio.py                       # 6 de 6 comprobaciones de la ficha
python registrar_pruebas.py                        # deja docs/registro_pruebas.md
```

El registro de la última corrida queda en [`docs/registro_pruebas.md`](docs/registro_pruebas.md): fecha, servicio probado, resultado y una fila por caso.

## Decisiones técnicas

El detalle de cada una, con las alternativas descartadas y lo que cuesta, está en [`docs/decisiones.md`](docs/decisiones.md). Aquí va el resumen.

- **Gemini como único proveedor, sin modelo local (D-01).** El mismo proveedor genera y calcula los embeddings del índice; no hay modelo local ni ajuste fino. El costo está en las limitaciones: sin clave no hay consultas y la respuesta sale en español.
- **Recuperación con umbral antes de generar (D-02).** Los 10 documentos del corpus viven indexados en Chroma con embeddings de Gemini; antes de generar se descartan los fragmentos que quedan por encima del umbral de distancia (`servicio/cadena.py`), así una pregunta fuera del corpus no se responde con cualquier cosa. El precio está en las limitaciones: el índice necesita la clave y se construye una vez.
- **Un contrato en cada borde y errores uniformes (D-03).** La entrada se valida con pydantic y los errores tienen una sola forma, `{codigo, mensaje}`, para 404, 405, 422 y 500: quien consulta escribe un solo manejador.
- **Defensa en capas, no solo un prompt (D-04).** Un filtro revisa la pregunta, otro los fragmentos recuperados y otro la salida; además se descarta la respuesta que no se apoya en el corpus. Las reglas leen palabras, y lo que no ven está en las limitaciones.
- **Dos contenedores (D-05).** La interfaz solo llama a la API por el nombre del servicio en la red de la composición: no tiene la clave ni acceso al modelo, y por eso no puede filtrarla.
- **La documentación de la API se genera y se comprueba (D-06).** [`docs/api.md`](docs/api.md) sale de ejecutar los ejemplos contra el servicio, y `--comprobar` falla si quedó viejo; un documento escrito a mano se desactualiza sin que nadie lo note.
- **Modelo simulado por omisión, y falla a la vista (D-07).** `MODELO_ACTIVO=simulado` hace deterministas las pruebas y no gasta cuota. Con el modelo real y sin clave el servicio responde 503 en vez de contestar con otro sin avisar, y el respaldo solo actúa con `PERMITIR_RESPALDO=1`.
- **Configuración leída dentro de funciones (D-08).** `servicio/config.py` no lee el entorno al importarse, así `/docs` y `/salud` responden en un equipo sin clave y el fallo aparece donde se usa la pieza que falta.

## Limitaciones conocidas

Cada una está en [`docs/limitaciones.md`](docs/limitaciones.md), con su origen, el riesgo que la cubre, su efecto y lo que se decidió.

- **LIM-01. Sin `GEMINI_API_KEY` no hay consultas, y el fallo ya usa el contrato de errores.** El servicio arranca y `/salud` responde, pero `/consulta` no puede buscar en el corpus porque los embeddings de la recuperación necesitan la clave: desde U3.2-04 responde 503 con `codigo: modelo_no_disponible` y el motivo, igual que las demás rutas. La fila se conserva en `docs/limitaciones.md` como historia de lo que se corrigió.
- **LIM-02. El catálogo no dice qué preguntas cubre el corpus.** `GET /documentos` trae título y sección de cada documento, así que saber si una pregunta propia está cubierta exige abrir el corpus a mano.
- **LIM-03. Una orden disfrazada con guiones evade el filtro de entrada**; la limpieza de la salida acota el daño y la orden no obtiene datos del hotel.
- **LIM-04. No detecta una afirmación agregada** a una respuesta correcta si no trae cifras.
- **LIM-05. No detecta cifras escritas con letras**, que pueden llegar sin respaldo del corpus.
- **LIM-06. No responde en inglés.** Contesta en español aunque la pregunta venga en inglés; RF-05 quedó fuera del MVP.
- **El umbral no entiende de sinónimos.** Una pregunta con otras palabras que las del corpus puede quedar por encima del umbral y responderse con `sin_fuentes` en vez de con un dato.
- **El índice vive fuera de git.** El primer arranque indexa 42 fragmentos y consume cuota; en la composición se conserva en el volumen `indice` y en el equipo en `vectorstore/`.
- **El costo medido no es el del servicio.** `registro_rag.py` mide las consultas de los scripts del módulo 2; las del servicio HTTP no llevan registro de tokens.
- **Sin integración continua ni paquete instalable.** Las verificaciones son manuales, con los scripts de la raíz y la prueba en frío.

## Estructura de carpetas

- `src/` : almacena el código fuente del proyecto: cliente, pipeline, corpus, recuperación y medición.
- `servicio/` : la capa HTTP del hotel (`servicio/main.py`, `logica.py`, `esquemas.py`, `errores.py`, `config.py`).
- `interfaz/` : el segundo servicio, una interfaz web mínima con su `Dockerfile`, su `requirements.txt` y su `.dockerignore`.
- `docs/` : documentación técnica del proyecto y de orientación en la fase de proyecto (**!= PRODUCCIÓN**).
- `docs/decisiones.md` : las ocho decisiones de arquitectura, con su contexto, lo que se descartó y lo que cuesta.
- `docs/limitaciones.md` : una fila por limitación, con su origen en el código, el riesgo que la cubre y lo que se decidió.
- `docs/verificacion_cruzada.md` : el registro de la revisión de un par, con los seis criterios y las decisiones.
- `tests/` : la suite del servicio HTTP (`test_api.py`); las unitarias del núcleo viven junto al código (`src/test_*.py`).
- `datos/corpus_hotel/` : los 10 documentos del corpus, con front-matter.
- `vectorstore/` : el índice persistido de Chroma (fuera de git; se reconstruye con `src/indexar_corpus.py`). Dentro de la composición vive en el volumen `indice`.
- `imgs/` : imagenes de prueba para la consulta de reconocimiento de patentes por IA.
- `Dockerfile` y `.dockerignore` : la receta de la imagen de la API y lo que no debe entrar en ella.
- `compose.yaml` : la composición de los dos servicios, con versión fija de imagen y `depends_on`.
- `arranque.sh` : lo que ejecuta el contenedor de la API al arrancar; indexa el corpus si aún no hay índice.
- `requirements.txt` : las dependencias que instala la imagen de la API (reproductibilidad).
- `requirements-dev.txt` : lo anterior más lo que solo se usa en el equipo (`pytest`, cliente HTTP, demo).
- `pytest.ini` : configuración mínima de pytest; apunta la corrida por defecto a las 28 suites de `src/`, `tests/` y `tests/parciales/`.
- `.env.example` : plantilla de las variables de entorno requeridas por el proyecto, sin valores secretos.
- `.gitignore` : restringe el acceso a los ficheros y carpetas listadas en el archivo `.gitignore`, de modo que no sean almacenados ni publicados en el servidor Git.

## Documentación

Cada módulo con lógica de aplicación tiene su ficha con qué hace, cómo se usa y con qué hay que tener cuidado: son 74 fichas en `docs/readmes/`, con el índice y la lectura sugerida en [`docs/readmes/README.md`](docs/readmes/README.md). Los 19 scripts de evidencia y las suites de pruebas no llevan ficha individual: se agrupan por familia en ese mismo índice, porque su evidencia es otro documento del repositorio.

Las decisiones de arquitectura están en [`docs/decisiones.md`](docs/decisiones.md): ocho decisiones con su estado, el contexto que las hizo necesarias, las alternativas que se descartaron y lo que cuestan. Las limitaciones están en [`docs/limitaciones.md`](docs/limitaciones.md): una fila por limitación con el origen que la declara en el código (`ataques:A-07`, `alucinaciones:H-04`, `matriz_modelo:MP-08`, `transferencia:T-05` y `T-06`), el riesgo de la matriz que la reconoce, su efecto y lo que se decidió. `verificar_decisiones.py` cruza los dos documentos con el `README` y con la matriz de riesgos; no se edita nada a mano sin volver a pasarlo.

La referencia de la API está en [`docs/api.md`](docs/api.md): las cuatro operaciones con sus estados y ocho respuestas ejecutadas contra el servicio. No se edita a mano —el propio documento lo dice— porque la escribe `generar_api_md.py` a partir del contrato y de `ejemplos_api.py`, y `--comprobar` falla si quedó vieja.

El diario de fricción del caso modelo está en [`docs/diario_de_friccion.md`](docs/diario_de_friccion.md): trece momentos en que un lector nuevo se detuvo al seguir un README de seis líneas, cada uno con la sección que lo habría evitado. Se cuenta con `contar_friccion.py`, que además comprueba que este README tenga las diez secciones que el diario pide.

La prueba de transferencia está en [`docs/prueba_transferencia.md`](docs/prueba_transferencia.md): un recorrido sin contexto puso en marcha un clon del proyecto usando solo este `README` y `docs/api.md`, y quedó anotado cada momento en que se detuvo, con su causa y su arreglo. Los datos viven en `transferencia.py`, el registro lo escribe `registrar_transferencia.py` con su huella, y `verificar_transferencia.py` comprueba que cada arreglo esté hecho y que el registro no esté viejo.

La ficha de diseño funcional del proyecto está en [`docs/ficha_diseno_funcional.md`](docs/ficha_diseno_funcional.md), con su diagrama en [`docs/diagrama_arquitectura.png`](docs/diagrama_arquitectura.png) (fuente `.dot` versionada al lado) y el registro de la revisión cruzada del alcance en [`docs/revision_alcance.md`](docs/revision_alcance.md). El registro de la verificación cruzada del despliegue, con los seis criterios y la decisión de cada hallazgo, está en [`docs/verificacion_cruzada.md`](docs/verificacion_cruzada.md). Los scripts que crean y comprueban la documentación viven en la raíz y no gastan cuota de API:

```bash
python crear_ficha.py              # escribe el esqueleto; no sobrescribe una ficha existente
python verificar_ficha.py          # forma de las secciones 1 a 3
python resumen_ficha.py            # hechos objetivos para el revisor
python verificar_ficha_completa.py # las cinco secciones y la revisión
python presupuesto_alcance.py      # qué funcionalidades caben en las horas disponibles
python contar_friccion.py --readme README.md  # las secciones que pide el diario de fricción
python generar_api_md.py           # escribe docs/api.md ejecutando los ejemplos
python generar_api_md.py --comprobar  # falla si el documento quedó viejo
python verificar_transferencia.py  # seis reglas sobre la prueba de transferencia
python verificar_decisiones.py     # siete reglas sobre decisiones y limitaciones
```

## Pruebas automatizadas

La suite de pruebas usa **pytest** y no consume cuota: reemplaza `requests.post`, `time.sleep` y las funciones del proyecto por dobles de prueba, y los índices vectoriales de prueba se construyen con `DeterministicFakeEmbedding` en un directorio temporal, así que no hace ninguna llamada real. La suite del servicio va por el mismo camino: `tests/test_api.py` recorre la tabla de `casos.py` y sustituye `servicio.logica.responder` por una respuesta fija.

```bash
pip install -r requirements-dev.txt   # la suite necesita pytest, no está en requirements.txt
python -m pytest -q                   # 287 casos: 284 pasan y 3 se omiten sin clave
python -m pytest src/test_cliente.py -v   # un solo archivo, con el nombre de cada caso
python -m pytest tests/test_api.py -v     # los 25 casos del contrato HTTP, uno por caso V-/I-
python -m pytest tests/parciales/test_readme.py -q   # las 10 del verificador del README
python -m pytest tests/parciales/test_api_md.py -q   # las 17 del generador de la referencia
python -m pytest tests/parciales/test_transferencia.py -q   # las 7 de la prueba de transferencia
python -m pytest tests/parciales/test_decisiones.py -q   # las 7 de decisiones y limitaciones
```

Se escribe `python -m pytest` y no `pytest` a secas porque así se usa el
intérprete del entorno activo también en Windows, donde `pytest` puede resolverse
a otro entorno. `pytest.ini` es quien decide qué se corre, así que la primera
orden ejecuta las 28 suites del proyecto sin enumerarlas.


Qué cubre cada caso, y por qué se mockea así, está en [`docs/readmes/test_cliente.md`](docs/readmes/test_cliente.md). Los quince casos de la tabla, con su corrida real, están en [`docs/registro_pruebas.md`](docs/registro_pruebas.md).

## Salidas

La mayoría de los comandos **imprimen en consola**. Los artefactos que escribe el código son `prompts/registro.json` (lo reescribe `consistencia.py` en cada corrida), `vectorstore/` (el índice persistido, ignorado por Git), `resultados_evaluacion.txt` (una corrida de evaluación por archivo), `registros_latencia_costo.jsonl` (una línea por consulta medida) y `docs/registro_pruebas.md` (lo reescribe `registrar_pruebas.py` en cada corrida). Python puede crear `__pycache__/`, que está ignorado por Git.

| Comando | Salida en consola | Fichero generado |
|---|---|---|
| `python src/consulta.py` | Texto crudo del modelo + campos `categoria`, `confianza`, `explicacion` | Ninguno |
| `python src/cliente_reintento.py` | Texto crudo + campos + nº de intento + costo estimado | Ninguno |
| `python src/cliente_reintento_rate_limit.py` | Costo por consulta, `Respuesta i: …` y costo total del ensayo | Ninguno |
| `python src/consulta_y_consumo.py` | Costo estimado en USD + respuesta | Ninguno |
| `python src/consumir_gemini.py` | 4 latencias, promedio y costo de la última consulta | Ninguno |
| `python src/consistencia.py` | Respuestas/errores por intento + resumen `exitos/intentos` | `prompts/registro.json` |
| `python src/comparativa_pricing_hotel.py` | Métricas por modelo + tabla Markdown comparativa | Ninguno |
| `python src/comparativa_pricing_img.py imgs/patente1.jpg` | Placa extraída + métricas + tabla Markdown | Ninguno |
| `python src/cliente.py` | Cliente modular: costo de la operación y acumulado + respuesta | Ninguno |
| `python src/pipeline.py` | Conteo de palabras + lista de tokens | Ninguno |
| `python src/pipeline_2.py` | `Coincidencia: …%` entre la referencia y la respuesta | Ninguno |
| `python src/indexar_corpus.py` | Resumen de chunks indexados y omitidos | `vectorstore/` (ignorado por Git) |
| `python src/recuperacion.py` | Prompt con el contexto numerado y el mapa de citas | Ninguno |
| `python src/evaluacion_recuperacion.py` | Una línea de precisión y recall por pregunta + promedio | `resultados_evaluacion.txt` |
| `python src/registro_rag.py` | Tokens, latencia por etapa y costo de cada consulta | `registros_latencia_costo.jsonl` |
| `uvicorn servicio.main:app --reload` | Una línea por petición atendida; el detalle queda en `/docs` | Ninguno |
| `python verificar_servicio.py` | `PASA`/`FALLA` por comprobación y el total | Ninguno |
| `python cliente_externo.py` | `PASA`/`FALLA` por caso y `N de 15 casos cumplidos` | Ninguno |
| `python registrar_pruebas.py` | `Registro escrito en docs/registro_pruebas.md: 15 de 15 casos` | `docs/registro_pruebas.md` |
| `docker compose up -d --build` | Descarga y construcción de las dos imágenes, y el arranque de los servicios | Volumen `indice` con el índice |
| `python verificar_dockerfile.py` | `PASA`/`FALLA` por regla y `7 de 7 reglas cumplidas` | Ninguno |
| `python buscar_secretos.py hotel-amaru/api:0.1` | `PASA`/`FALLA` por comprobación y el total | Ninguno |
| `python verificar_imagen.py` | `PASA`/`FALLA` por comprobación y el total | Volumen `volumen-verificacion-imagen` |
| `python verificar_stack.py` | `PASA`/`FALLA` por comprobación y el total | Volumen `hotel-amaru_indice` |
| `python verificar_entrega.py` | `PASA`/`FALLA` por comprobación y el total | Ninguno |
| `python app.py` | Dos bloques ASCII de `cowsay` | Ninguno |

`prompts/registro.json` tiene esta forma:

```json
{
  "HotelAmaru": {
    "exitos": 3,
    "intentos": 3
  },
  "HotelSpaLasTaguas": {
    "exitos": 1,
    "intentos": 3
  }
}
```

## Problemas frecuentes

> **Bind for 0.0.0.0:8000 failed: port is already allocated.** Otro programa o
> contenedor usa el puerto. Detén lo que lo ocupa (`docker ps --filter
> publish=8000`) o cambia el número de la izquierda en `ports` de `compose.yaml`
> y en las direcciones del inicio de `verificar_stack.py`.

> **La interfaz responde 502.** La API no está disponible: mira
> `docker compose logs api`. Si el contenedor de la API está reiniciándose, el
> healthcheck la marca `unhealthy` y la interfaz no arranca (`depends_on`).

> **`/salud` dice `sin clave`.** Es normal si no completaste `GEMINI_API_KEY` en
> `.env`. Si la completaste, recrea los contenedores: `docker compose up -d`.

> **En Windows PowerShell `curl` no es `curl`.** Es un alias de
> `Invoke-WebRequest` y además no agrupa el cuerpo JSON con comillas simples, así
> que los ejemplos de `docs/api.md` fallan con un `422`. Escribe `curl.exe` o usa
> la línea `python -c "import httpx2; ..."` que acompaña a cada ejemplo: da la
> misma respuesta sin depender de la consola.

> **`/consulta` responde 503 con `codigo: modelo_no_disponible` y `/salud` dice
> `sin clave`.** Los embeddings de la recuperación necesitan la clave: sin ella
> el servicio arranca y responden `/salud` y `/documentos`, pero no puede buscar
> en el corpus. Completa `GEMINI_API_KEY` en `.env` —o expórtala en la sesión si
> arrancas sin Docker— y repite; el motivo viaja en el cuerpo de la respuesta y
> también queda en el registro del servicio, en `docker compose logs api` o en la
> consola de `uvicorn`. Es el mismo contrato de error que usan las demás rutas,
> así que un cliente lo distingue por el código y no por el texto.

> **`No indexes found` o respuestas vacías.** El volumen del índice está vacío y
> la clave faltaba en el primer arranque: `docker compose down -v` y vuelve a
> levantarlo con la clave en `.env`.

> **`network default not found`.** Red inconsistente de Compose:
> `docker compose down` y `docker compose up -d`.

> **El build se queda en `pip install`.** `requirements.txt` se generó con
> `pip freeze` sobre otra versión de Python y puede fijar una dependencia que no
> tiene ruedas para la de la imagen: baja esa línea a la última versión que la
> soporte (`numpy==2.4.6` para Python 3.11) y vuelve a construir. Con
> `docker build --progress=plain` se ve en qué paso se queda.

> Cada consulta consume cuota. Si aparece un 429, espera o cambia `MODELO` en el
> `.env`. `consistencia.py` no tiene guardia `__main__`: se ejecuta al importarlo.
> `pipeline_2.py` tampoco la tiene: imprime la coincidencia al importarse.

> Hay una sola implementación del cliente modular (`src/cliente.py`) y una sola suite (`src/test_cliente.py`, apuntada por `pytest.ini`), así que `pytest` a secas ya ejecuta las pruebas del cliente. La versión de referencia de la política de reintentos sigue siendo `src/cliente_reintento.py`.

## Reglas y seguridad

- Ningún secreto (contraseña, llave de API, token) va escrito directamente en el código ni en ningún archivo que se suba al repositorio.
- Cada proyecto nuevo tiene su propio entorno virtual: no se comparten dependencias entre proyectos distintos.
- Todo el trabajo que se entrega en este programa vive en un repositorio de GitHub, sin excepción.

## Bitácora — Registro del ensayo de instalación limpia

> **Fecha: 22/10/2026**
- Encontrado: librerías no actualizadas en requirements.txt.
- Corregido: `pip freeze > requirements.txt`.
- Resultado tras la corrección: Reproductibilidad de repositorio.

> **Fecha: 22/10/2026**
- Encontrado: En el README.md, no aparece el link del repositorio.
- Corregido: Se puso el link correcto del repositorio.
- Resultado tras la corrección: El repositorio se clonó de forma satisfactoria.

> **Fecha: 23/10/2026**
- Encontrado: módulos faltantes.
- Corregido: Se incorporaron módulos faltantes en ficheros .py (v.g.: armar_peticion.py, parsear_respuesta.py, entre otros), los cuales se importan y se invocan.
- Resultado tras la corrección: aplicación funcional.

> **Fecha: 23/10/2026**
- Encontrado: No existían README para cada fichero.
- Corregido: Se agregan README para cada fichero, con enlace en README principal.
- Resultado tras la corrección: Robustecimiento de la documentación.

> **Fecha: 24/10/2026**
- Encontrado: Fichero README de la raíz del proyecto con información que distrae de una vista general del proyecto.
- Corregido: Se eliminó el índice duplicado del README principal y se enlazó `docs/readmes/README.md`.
- Resultado tras la corrección: README principal más breve y con enlaces válidos a la documentación por fichero.

> **Fecha: 24/10/2026**
- Encontrado: Fichero `.env.example` no actualizado.
- Corregido: Se actualiza `.env.example`.
- Resultado tras la corrección: Reproductibilidad del repositorio.


> **Fecha: 24/10/2026**
- Encontrado: `.gitignore` estaba pasando ficheros en subdirectorio `.postman`.
- Corregido: Se actualiza la regla en `.gitignore`.
- Resultado tras la corrección: Reproductibilidad del repositorio.

> **Fecha: 24/10/2026**
- Encontrado: El README principal no seguía el orden acordado y la sección de pruebas no reflejaba su estado real.
- Corregido: Se reordenaron las secciones y se indicó que `tests/` aún no tiene pruebas automatizadas.
- Resultado tras la corrección: README con la estructura acordada y la sección de pruebas actualizada.

> **Fecha: 24/10/2026**
- Encontrado: `.postman/resources.yaml` seguía versionado pese a la regla de `.gitignore`.
- Corregido: Se dejó de trackear con `git rm --cached .postman/resources.yaml`.
- Resultado tras la corrección: El archivo queda ignorado y fuera del repositorio, sin borrarlo del disco.

> **Fecha: 24/10/2026**
- Encontrado: `prompts/registro.json` conservaba una corrida fallida e incompleta.
- Corregido: Se regeneró el registro de ambos prompts con `gemini-flash-latest` y reintentos espaciados.
- Resultado tras la corrección: Registro completo: `HotelAmaru` 3/3 y `HotelSpaLasTaguas` 1/3 (dos intentos con 429).

> **Fecha: 15/11/2026**
- Encontrado: `src/cliente_reintento.py` mezclaba un mock con el cliente real, arrancaba código a nivel de módulo y fallaba con `NameError` al ejecutarse.
- Corregido: se reescribió como capa de reintentos sobre `consulta_y_consumo.enviar_peticion`, con clasificación de errores, backoff exponencial con jitter, validación de `.env`, `main()` y guardia `__main__`; se agregó su ficha en `docs/readmes/cliente_reintento.md`.
- Resultado tras la corrección: compilación, import sin efectos y política de reintentos verificadas con un doble de prueba. La consulta real quedó pendiente: el proveedor rechazó la `GEMINI_API_KEY` del `.env` (HTTP 401, "API key not valid") y el script lo reportó como error definitivo, sin reintentar.

> **Fecha: 16/11/2026**
- Encontrado: `src/cliente_reintento_rate_limit.py` tenía el bloque original entrecomillado (código muerto, líneas 1-63) y el bloque activo con indentación mixta (1 espacio, espacios+tab y tabulaciones), por lo que no compilaba (`IndentationError` en `import os`, `TabError` en la línea 95). Además importaba `armar_peticion` y `extraer_texto` desde `cliente_api`, que no las define, y desarmaba mal la tupla de `armar_peticion`. Su `enviar_peticion` local usaba `timeout=10` y un modelo hardcodeado, ignorando `MODELO` del `.env`.
- Corregido: se eliminó el bloque muerto, se reindentó el bloque activo a 4 espacios y se reescribió sobre el cliente del proyecto (`armar_peticion` + `consulta_y_consumo.enviar_peticion`, con `timeout=60` y `Retry-After`), convirtiendo `HTTPError` (400/404) en `RuntimeError` y reportando `ValueError` (401/403) sin traceback; se agregó su ficha en `docs/readmes/cliente_reintento_rate_limit.md` y su entrada en el índice.
- Resultado tras la corrección: `tabnanny`, `compile`, import y el bucle completo de 10 consultas verificados con un doble de prueba (HTTP 200, 429, 503, 400, 404, 403 y caída de red), sin gastar cuota. La corrida real quedó pendiente de cuota.

> **Fecha: 17/11/2026**
- Encontrado: `cliente.py` (raíz) seguía siendo un borrador (imports duplicados de `cliente_api`, `consumir_gemini` y `consulta_y_consumo`, `armar_peticion` llamada con 3 argumentos y sin `enviar_peticion`); `src/test_cliente.py` usaba `con_reintento` sin importarlo y no existía un módulo `cliente` importable desde `src/`; pytest no estaba instalado ni declarado en `requirements.txt`.
- Corregido: se reescribieron `cliente.py` y su espejo `src/cliente.py` con las cuatro funciones (`enviar_peticion`, `con_reintento`, `registrar_costo`, `consultar_modelo`) y la clasificación 401/403 → `ValueError`, 429/5xx → `TimeoutError`; se ampliaron las dos suites a 17 pruebas (20 casos) con docstrings explicativos; se agregó `pytest` al `requirements.txt`, `.pytest_cache/` al `.gitignore`, un `pytest.ini` y las fichas `cliente.md`, `cliente_src.md` y `test_cliente.md`.
- Resultado tras la corrección: `pytest`, `pytest test_cliente.py -v` y `pytest src/test_cliente.py -v` dan 20 casos aprobados cada uno, sin tráfico de red; se comprobó con un plugin temporal que cada suite importa su propio módulo (`cliente.py` y `src/cliente.py`).

> **Fecha: 17/11/2026**
- Encontrado: `cliente.py` y `test_cliente.py` de la raíz eran copias espejo de `src/cliente.py` y `src/test_cliente.py`; mantener dos versiones obligaba a replicar cada cambio y a ejecutar la suite por separado en cada carpeta.
- Corregido: se eliminaron las copias de la raíz y la ficha `cliente_src.md`; `src/cliente.py` y `src/test_cliente.py` quedan como únicos, `pytest.ini` apunta a `src/test_cliente.py` y se actualizaron el README, el índice y las fichas.
- Resultado tras la corrección: `pytest` recoge 20 casos y los aprueba; `python src/cliente.py` y `python app.py` conservan su comportamiento.

> **Fecha: 17/11/2026**
- Encontrado: `src/pipeline.py` y `src/pipeline_2.py` no tenían ficha ni aparecían en el índice ni en las tablas del README.
- Corregido: se agregaron `docs/readmes/pipeline.md` y `docs/readmes/pipeline_2.md` (uso, funciones, salidas reales y advertencias), sus enlaces en el índice y sus filas en las tablas de scripts y salidas; la tabla de estado pasa a 18 fichas.
- Resultado tras la corrección: los dos scripts quedan documentados sin tocar código; `pytest` sigue en 20 casos aprobados.

> **Fecha: 08/12/2026**
- Encontrado: los cuatro módulos nuevos del flujo RAG (`indexar_corpus.py`, `recuperacion.py`, `evaluacion_recuperacion.py`, `registro_rag.py`) no tenían ficha en `docs/readmes/` ni aparecían en el índice, aunque el README promete una ficha por cada `.py`.
- Corregido: se agregaron `docs/readmes/indexar_corpus.md`, `recuperacion.md`, `evaluacion_recuperacion.md` y `registro_rag.md` con el mismo formato que las anteriores (ubicación, qué hace, uso con salida real, tabla de funciones y advertencias), más su enlace en el índice; un commit por ficha.
- Resultado tras la corrección: `docs/readmes/` pasa de 18 a 22 fichas y cada `.py` nuevo queda documentado con sus números reales (42 chunks, precision 0.333 / recall 0.955, 359 → 490 tokens al subir `k`); sin cambios en código, `pytest` sigue en 113 casos aprobados.

> **Fecha: 08/12/2026**
- Encontrado: el README seguía declarando 18 fichas y fijaba la última verificación en 17/11/2026, dos fechas que dejaron de ser ciertas al cerrar la U2.5.
- Corregido: la tabla de estado pasa a 22 fichas, la línea de Estado apunta a 08/12/2026 y el índice aclara que `test_cliente.py` son 20 casos dentro de las 10 suites que suman 113.
- Resultado tras la corrección: los conteos del README coinciden con el contenido real de `docs/readmes/` y con `pytest -q`; los enlaces del índice resuelven a ficheros existentes.

> **Fecha: 08/12/2026**
- Encontrado: al cerrar la unidad 3.3 el repositorio no tenía imagen de la API, ni composición de servicios, ni verificadores del despliegue, y el `README` no permitía levantar la solución sin conocer el proyecto.
- Corregido: se agregaron `Dockerfile` y `.dockerignore` (Python 3.11 fijo, usuario `app` sin privilegios, `HEALTHCHECK` y el índice en un volumen), `arranque.sh`, `requirements-dev.txt` (la imagen ya no instala `pytest`, `httpx2` ni `cowsay`), `servicio/config.py` con la configuración leída dentro de funciones, `GET /salud` ampliado con `entorno` y `modelo` (nunca la clave), el segundo servicio en `interfaz/` con su propio `Dockerfile`, `.dockerignore` y `requirements.txt`, la composición en `compose.yaml` (`depends_on` con `service_healthy` y direcciones por nombre de servicio) y los verificadores `verificar_dockerfile.py`, `verificar_imagen.py`, `buscar_secretos.py`, `verificar_stack.py` y `verificar_entrega.py`. El `README` pasó a tener las seis secciones que documentan el procedimiento: Requisitos, Configuración, Cómo arrancar, Cómo comprobar que funciona, Cómo detener y Problemas frecuentes.
- Resultado tras la corrección: `verificar_dockerfile.py` da 7 de 7 en el `Dockerfile` de la API y en el de `interfaz/`; `buscar_secretos.py` da 4 de 5 (SEC-4 espera la imagen construida); `pytest` sigue en 138 casos aprobados y el `.env.example` quedó sin valores secretos. Las comprobaciones que necesitan Docker (`verificar_imagen.py`, `verificar_stack.py`, `verificar_entrega.py`) quedan pendientes de una corrida en un equipo con Docker Compose instalado.

> **Fecha: 09/12/2026**
- Encontrado: la unidad 3.3 quedó cerrada con los verificadores del despliegue sin correr. El daemon de Docker no era accesible desde la sesión (`permission denied` sobre el socket), `docker compose` no estaba instalado y `requirements.txt`, generado con `pip freeze` sobre Python 3.14, fijaba `numpy==2.5.5`, versión que exige Python 3.12 y detenía la construcción sobre `python:3.11-slim`. Con la imagen construida, además, `SEC-4` marcaba como secreto el `GPG_KEY` que la imagen oficial de Python hereda en su `ENV`.
- Corregido: se instaló el plugin oficial de Compose (v5.8.1), se abrió una sesión con el grupo `docker` activo y `requirements.txt` pasó a `numpy==2.4.6`, la última con ruedas para 3.11, con el motivo escrito en el archivo. `SEC-4` de `buscar_secretos.py` descuenta ahora los pares que ya trae la imagen base del `FROM` y solo informa lo que añade la imagen propia; la prueba negativa con una imagen que declara una clave propia sigue dando `FALLA`.
- Resultado tras la corrección: `verificar_dockerfile.py` 7 de 7 en el `Dockerfile` de la API y en el de `interfaz/`; `buscar_secretos.py` 5 de 5 con la imagen de la API y con la de la interfaz; `verificar_imagen.py` 6 de 6 (15 de 15 casos); `verificar_stack.py` 7 de 7 y `down` sin restos; `verificar_entrega.py` 7 de 7; `pytest` 138 casos aprobados. Las imágenes son `hotel-amaru/api:0.1` (715 MB) y `hotel-amaru/interfaz:0.1` (154 MB).
- Verificado además en un clon limpio (`git clone` en /tmp, sin `.env` ni `venv`): `verificar_dockerfile.py` 7 de 7 en los dos `Dockerfile`, `buscar_secretos.py` 5 de 5, `verificar_entrega.py` 7 de 7 y `pytest` 138 casos aprobados. Para lograrlo, `src/test_orquestacion.py` fija una clave de relleno antes de importar `enrutamiento`, que construye el modelo al importarse y sin `.env` impedía la recolección.

> **Fecha: 08/12/2026**
- Encontrado: el `README` no tenía secciones de decisiones ni de limitaciones, la tabla de configuración no documentaba `API_URL`, los requisitos pedían Python 3.10 mientras la imagen usa 3.11, citaba `main.py` sin decir de qué carpeta, y no decía ni cómo correr las pruebas ni cómo arrancar sin Docker. El verificador del README daba 3 de 8 y la prueba en frío fallaba en el arranque.
- Corregido: se agregaron `verificar_readme.py` (ocho reglas), `probar_en_frio.py` (cinco pasos sobre un clon limpio) y las diez pruebas del verificador; el `README` ganó las secciones de Decisiones técnicas y Limitaciones conocidas, la fila de `API_URL`, el arranque sin Docker, el comando de pruebas con `python -m pytest`, la versión correcta de Python y la ruta `servicio/main.py`. `.env.example` declara `API_URL` y `pytest.ini` apunta a las 25 suites.
- Resultado tras la corrección: `verificar_readme.py` 8 de 8 (74 comandos y 55 rutas citadas, todas existentes); `probar_en_frio.py` 5 de 5 sobre un clon del repositorio; `python -m pytest -q` recoge 255 casos, 252 pasan y 3 se omiten sin clave.
- Hallazgo que queda abierto: sin `GEMINI_API_KEY`, `/consulta` responde 500 con el motivo en el registro, en vez del error `{codigo, mensaje}` que usan las demás rutas. Queda documentado en Limitaciones conocidas y en Problemas frecuentes, y pendiente de la unidad que unifique los errores del servicio.

> **Fecha: 08/12/2026**
- Encontrado: al cerrar la unidad 3.6 quedaban dos referencias colgantes. Las observaciones `T-05` y `T-06` de la prueba de transferencia declaraban limitaciones de producto (`LIM-01` y `LIM-02`), pero no existían los documentos que debían recogerlas y ningún riesgo de la matriz las reconocía; además no había `docs/decisiones.md` ni `docs/limitaciones.md`, así que el Gate 3 dependía de artefactos inexistentes.
- Corregido: se agregaron `R-10` (sin clave, la consulta falla fuera del contrato de errores; límite `T-05`) y `R-11` (el catálogo no dice qué preguntas cubre el corpus; límite `T-06`) a `riesgos.py`, y se regeneró `docs/matriz_riesgos.md`. Se escribieron `docs/decisiones.md` con ocho decisiones (`D-01` a `D-08`), `docs/limitaciones.md` con seis filas (`LIM-01` a `LIM-06`, cada una con el origen que la declara en el código) y `verificar_decisiones.py` con sus siete reglas; el `README` cita las ocho decisiones y las seis limitaciones y enlaza los dos documentos. Se agregaron `tests/parciales/test_decisiones.py` (7 casos), la prueba que fija el comportamiento de `LIM-02` en `tests/parciales/test_catalogo.py` y la ficha `docs/readmes/verificar_decisiones.md`.
- Resultado tras la corrección: `verificar_decisiones.py` 7 de 7; `verificar_riesgos.py` 6 de 6 con 11 riesgos y 21 evidencias; `verificar_matriz.py` y `verificar_transferencia.py` siguen en 6 de 6; `verificar_readme.py` 8 de 8; `pytest` 287 casos, 284 pasan y 3 se omiten sin clave. Los tres fallos provocados (decisión sin costo, limitación registrada que nadie declara y decisión que el `README` deja de citar) se informan con su identificador.

> **Fecha: 09/12/2026**
- Encontrado: `LIM-01` seguía abierta. Sin `GEMINI_API_KEY`, `POST /consulta` no devolvía el contrato `{codigo, mensaje}`: el recorrido llegaba a `crear_embeddings()`, que lanza `SystemExit` —un `BaseException` que ningún manejador de la API captura— y la petición se cortaba sin cuerpo. «500 en texto plano» describía el síntoma; la causa era el tipo de excepción y el lugar donde se lanzaba.
- Corregido: `servicio/cadena.py` comprueba la clave antes de abrir el índice y lanza `ModeloNoDisponible`, la excepción que `servicio/errores.py` ya traducía a `503 modelo_no_disponible`; la clase vive ahora en la cadena y `servicio/respaldo.py` la reexporta para no romper a quien la importaba de ahí. Se agregó el caso a `tests/test_api.py` (sin clave y con `PERMITIR_RESPALDO=0`), la fila de `docs/limitaciones.md` pasa a resuelta conservándose como historia, y la sección de problemas frecuentes del README dice el síntoma nuevo y su salida.
- Resultado tras la corrección: `/consulta` sin clave responde `503` con `{"codigo":"modelo_no_disponible","mensaje":"El modelo no esta disponible: falta GEMINI_API_KEY."}`; `pytest` sube un caso y sigue en verde; `verificar_decisiones.py` 7 de 7 y `verificar_readme.py` 8 de 8.

## Licencia

Este repositorio es **propietario**: todos los derechos están reservados y no se concede ninguna licencia, ni expresa ni implícita, para usar, copiar, modificar o distribuir su contenido. El texto completo está en [`LICENSE`](LICENSE). El acceso al repositorio no constituye cesión de derechos; para cualquier permiso, escriba a jorge@elabs.cl.

## Autor

Atte.-

Jorge Cárdenas Yañez </br>
[HitGub](https://github.com/JorgeCardenasY)</br>
[LinkedIn](https://www.linkedin.com/in/jorgecardenasy/) </br>
[eLabs.cl](https://www.elabs.cl/) </br>