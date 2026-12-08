# Diagnósticos de integración

Una nota breve por cada fallo de integración, con los cinco campos del método de
la lección U3.4-02: síntoma, dónde se rompió, causa, arreglo y qué lo evita.

Los dos fallos de abajo se reprodujeron con la composición levantada
(`docker compose up -d --build`) y la misma pregunta por la interfaz y por la
API. Las salidas citadas son las que devolvieron los comandos.

## Fallo 1: 500 al consultar el manual

- **Síntoma**: la interfaz responde 502 con `{"codigo":"error_interno"}` y la API
  500 con el mismo cuerpo genérico; el cliente no recibe ninguna pista.
- **Dónde se rompió**: `recuperar` entregó `contenido` en lugar de `texto`.
- **Causa**: renombre de un campo en un solo lado, sin actualizar el contrato ni
  las pruebas.
- **Arreglo**: `recuperar` vuelve a devolver `texto`.
- **Qué lo evita**: `exigir()` en la frontera de `ejecutar` y
  `tests/parciales/test_contratos.py`.

Cómo se encontró, nivel por nivel:

| Nivel | Comando | Lo que dijo |
| --- | --- | --- |
| 1. Servicios | `curl -s localhost:8080/salud` y `localhost:8000/salud` | `{"estado":"ok"...}` en los dos: nada está caído |
| 2. Interfaz y API | misma pregunta por `8080/preguntar` y `8000/consulta` | 502 y 500 con `error_interno`: el fallo es de la API |
| 3. Registro | `docker compose logs --no-log-prefix api` | `recuperar no cumple su contrato: 0.texto: Field required; 0.contenido: Extra inputs are not permitted` |
| 4. Cadena paso a paso | `python diagnostico.py` | `ok recuperar -> ... claves ['contenido', 'fuente']`, después `FALLA construir_prompt -> KeyError: 'texto'` |
| 5. Pruebas parciales | `python -m pytest tests/parciales -q --tb=no` | fallan las de `recuperar` y las de cadena; las de los demás componentes pasan |

Los niveles 3, 4 y 5 señalaron el mismo lugar con palabras distintas. Que la
excepción saltara en `construir_prompt` no lo hacía culpable: era el primero
que se dio cuenta.

## Fallo 2: 500 en toda consulta con el corpus cubierto

- **Síntoma**: la API responde 500 `error_interno` a cualquier pregunta, también
  a las que el corpus cubre; la interfaz responde 502 con el mismo cuerpo.
- **Dónde se rompió**: `servicio/logica.py`, en `responder`.
- **Causa**: al separar la cadena quedaron dos definiciones de `responder` en el
  mismo módulo —la nueva que delega y la vieja que llamaba a `abrir_indice`— y
  en Python gana la última. La vieja pedía un nombre que el módulo ya no
  importaba.
- **Arreglo**: se eliminó el bloque duplicado; `logica.py` conserva una sola
  definición, la que delega en `cadena.ejecutar`.
- **Qué lo evita**: el registro de la API, que en el nivel 3 dijo
  `NameError: name 'abrir_indice' is not defined` y la línea exacta, y la
  pregunta de comprobación por la interfaz al final del cambio. Las pruebas no
  lo vieron porque `tests/test_api.py` sustituye `logica.responder` por una
  respuesta fija: un doble tapa justo el camino que se quiere vigilar.

## Qué se aprendió

- El 500 genérico es correcto para el cliente y suficiente para el diagnóstico
  solo si el log guarda el detalle. Por eso `ContratoIncumplido` escribe su
  mensaje completo: nombra componente y campo, y nunca el valor.
- Un doble de prueba en el nivel HTTP deja sin cubrir la función real. La
  comprobación final tiene que pasar por la composición, no solo por pytest.
- Arreglar donde salta la excepción habría cambiado el consumidor
  (`construir_prompt`) para aceptar `contenido`. Los tres niveles coincidían en
  que el que se apartó del contrato fue el productor.
