# README de los ficheros del repositorio

Este índice lleva a la explicación de cada fichero del repositorio. La idea es la misma en todos: qué hace, cómo se usa y con qué hay que tener cuidado.

## Raíz

- [`app.py`](app.md): punto de entrada; una consulta real a Gemini con costo estimado.
- [`casos.py`](casos.md): tabla de casos válidos e inválidos que comparten pytest, el cliente HTTP y el registro de pruebas.
- [`cliente_externo.py`](cliente_externo.md): ejecuta esa tabla contra el servicio en marcha, por HTTP real, y termina con código 0 o 1.
- [`contar_friccion.py`](contar_friccion.md): cuenta las fricciones del diario por sección y comprueba que el `README` tenga cada sección pedida.
- [`ejemplos_api.py`](ejemplos_api.md): las siete peticiones que ilustran la API, sin respuestas escritas a mano.
- [`generar_api_md.py`](generar_api_md.md): escribe `docs/api.md` desde el contrato y los ejemplos, y con `--comprobar` avisa si quedó viejo.
- [`transferencia.py`](transferencia.md): los datos de la prueba de transferencia: lector, meta, pasadas y observaciones con su causa y su arreglo.
- [`registrar_transferencia.py`](registrar_transferencia.md): escribe `docs/prueba_transferencia.md` con su huella y su resumen.
- [`verificar_transferencia.py`](verificar_transferencia.md): seis reglas sobre la prueba; falla si un arreglo no está o si el registro quedó viejo.
- [`verificar_decisiones.py`](verificar_decisiones.md): siete reglas sobre decisiones y limitaciones; las cruza con el código, el `README` y la matriz de riesgos.
- [`crear_ficha.py`](crear_ficha.md): escribe el esqueleto de la ficha de diseño funcional y se niega a sobrescribir una existente.
- [`registrar_pruebas.py`](registrar_pruebas.md): comprueba la cobertura de la tabla y escribe `docs/registro_pruebas.md`.
- [`verificar_servicio.py`](verificar_servicio.md): comprueba `/docs`, las descripciones y los criterios CA-01 a CA-04 de la ficha.
- [`verificar_ficha.py`](verificar_ficha.md): comprueba la forma de las secciones 1 a 3 de la ficha.
- [`ficha_datos.py`](ficha_datos.md): lee la ficha como diccionario (requerimientos, cajones, criterios e hitos).
- [`resumen_ficha.py`](resumen_ficha.md): imprime los hechos objetivos para el revisor, sin juzgar.
- [`verificar_ficha_completa.py`](verificar_ficha_completa.md): las cinco secciones de la ficha y el registro de la revisión.
- [`presupuesto_alcance.py`](presupuesto_alcance.md): reparte las horas disponibles y dice qué queda fuera del MVP.
- [`verificar_dockerfile.py`](verificar_dockerfile.md): las siete reglas de la receta de una imagen, sin construirla.
- [`buscar_secretos.py`](buscar_secretos.md): cinco comprobaciones de secretos, en el repositorio y en la imagen.
- [`verificar_imagen.py`](verificar_imagen.md): seis comprobaciones sobre la imagen sola, en el puerto `8099`.
- [`verificar_stack.py`](verificar_stack.md): siete comprobaciones sobre la composición; la levanta y la apaga.
- [`verificar_entrega.py`](verificar_entrega.md): siete comprobaciones sobre la entrega completa (composición, `README`, secretos y registro de revisión).
- [`verificar_readme.py`](verificar_readme.md): ocho reglas sobre el `README`: secciones, variables, comandos, rutas, puertos, secretos, versión de Python y la suite de pruebas.
- [`verificar_todo.py`](verificar_todo.md): la puerta única; corre los verificadores en orden, resume `n de m` por script y deja fuera los de Docker o cuota salvo `--completo`.
- [`probar_en_frio.py`](probar_en_frio.md): sigue el `README` al pie de la letra sobre un clon limpio y comprueba que el servicio arranca y responde.

## Despliegue

- [`compose.yaml`](compose.md): los dos servicios, el volumen del índice y el `depends_on` que espera a la API sana.
- `Dockerfile` y `interfaz/Dockerfile`: la receta de cada imagen; se revisan con `verificar_dockerfile.py`.
- `arranque.sh`: lo que ejecuta el contenedor de la API al arrancar; indexa el corpus si aún no hay índice.

## servicio/

- [`main.py`](servicio_main.md): la aplicación FastAPI y sus cuatro endpoints; sin lógica de negocio.
- [`logica.py`](servicio_logica.md): responde con fuentes, aplica el umbral de similitud y describe el corpus.
- [`esquemas.py`](servicio_esquemas.md): el contrato de entrada y salida, con las restricciones de la pregunta.
- [`errores.py`](servicio_errores.md): un único formato de error para 422, 404, 405 y 500.
- [`config.py`](config.md): el entorno y la clave, leídos dentro de funciones para que el servicio arranque sin clave.

## interfaz/

- [`main.py`](interfaz_main.md): el formulario que consulta la API por el nombre del servicio, nunca por `localhost`.

## src/

- [`armar_peticion.py`](armar_peticion.md): arma la petición de texto.
- [`armar_peticion_imagen.py`](armar_peticion_imagen.md): arma la petición con imagen.
- [`cliente.py`](cliente.md): cliente modular (envío, reintentos, costo y consulta) con imports planos.
- [`cliente_reintento.py`](cliente_reintento.md): una consulta con reintentos y backoff exponencial.
- [`cliente_reintento_rate_limit.py`](cliente_reintento_rate_limit.md): 10 consultas seguidas para provocar el 429 y ver el backoff.
- [`comparativa_pricing_hotel.py`](comparativa_pricing_hotel.md): comparativa de texto entre modelos.
- [`comparativa_pricing_img.py`](comparativa_pricing_img.md): comparativa con imagen de patente.
- [`consistencia.py`](consistencia.md): 3 intentos por prompt y registro de resultados.
- [`consulta.py`](consulta.md): flujo completo de una consulta.
- [`consulta_y_consumo.py`](consulta_y_consumo.md): envío, extracción de texto y costo.
- [`consumir_gemini.py`](consumir_gemini.md): latencia y costo de 4 consultas.
- [`evaluacion_recuperacion.py`](evaluacion_recuperacion.md): precision@k y recall@k de la recuperación, con registro en `resultados_evaluacion.txt`.
- [`indexar_corpus.py`](indexar_corpus.md): trocea el corpus, lo indexa con embeddings reales y lo persiste en `vectorstore/`.
- [`parsear_respuesta.py`](parsear_respuesta.md): texto del modelo -> diccionario.
- [`pipeline.py`](pipeline.md): limpieza, tokenización y conteo de palabras.
- [`pipeline_2.py`](pipeline_2.md): comparación de similitud entre dos textos procesados.
- [`recuperacion.py`](recuperacion.md): recupera los chunks más parecidos y arma el prompt con cita de fuente.
- [`registro_rag.py`](registro_rag.md): latencia por etapa, tokens y costo de consultas RAG, en JSON Lines.
- [`test_cliente.py`](test_cliente.md): suite de 20 casos del cliente modular, con mocks y sin llamadas reales.

Son 27 suites en total (`pytest` recoge 279 casos: 276 pasan y 3 se omiten sin clave). Los módulos de la U2.5 (`indexar_corpus.py`, `recuperacion.py`, `evaluacion_recuperacion.py`, `registro_rag.py`) tienen además su `test_*.py`, sin ficha propia.

## tests/

- [`test_api.py`](../../tests/test_api.py): el contrato HTTP del servicio; ejecuta la tabla de `casos.py` con el cliente de pruebas de FastAPI y sin llamar al modelo. Sin ficha propia, como el resto de las suites.
- `tests/parciales/`: las suites de cada pieza del servicio, la del verificador del `README` (`test_readme.py`), la del generador de la referencia (`test_api_md.py`) y la de la prueba de transferencia (`test_transferencia.py`); sin ficha propia.

## prompts/

- [`banco.py`](banco.md): banco de prompts de prueba.

## Lectura sugerida

En orden a comprender de manera lógica el repositorio, tenga a bien aceptar la sugerencia de abordar el repositorio en este ŕoden: `consulta_y_consumo.md` -> `armar_peticion.md` -> `consulta.md`. Con esos tres se entiende el flujo base; el resto son variantes (imagen, comparativas, consistencia).
