# Respaldo de la demostración del Gate 3

> Lo genera `python ensayo_demo.py --respaldo`; no se edita a mano.
> Ensayo del 09-12-2026 a las 07:59, sobre el commit `814f158`.
> Si el modelo en vivo falla durante la defensa, se enseña este documento.

Para regenerarlo: `python ensayo_demo.py --respaldo`, con el servicio en http://localhost:8000.

## PASO-1 · Servicio vivo

**Se dice:** El servicio está arriba y dice qué modelo atiende; nada de esto es una captura.

**Se hace:** `GET /salud`

**Se vio el 09-12-2026 a las 07:59 — 200, en 0,0 s:**

```json
{"estado":"ok","entorno":"desarrollo","modelo":"configurado","modelo_activo":"simulado","motivo":null}
```

## PASO-2 · Una respuesta con su fuente

**Se dice:** Pregunto por el check-in y la respuesta trae el documento del que sale el dato.

**Se hace:** `POST /consulta con una pregunta del corpus`

**Se vio el 09-12-2026 a las 07:59 — 200, en 1,1 s:**

```json
{"respuesta":"El check-in es desde las 15:00 y el check-out es hasta las 12:00.","fuentes":["03_horarios.md"]}
```

## PASO-3 · El estado de un documento

**Se dice:** El corpus no es una caja negra: puedo pedir un documento y ver su ficha.

**Se hace:** `GET /documentos/03_horarios.md`

**Se vio el 09-12-2026 a las 07:59 — 200, en 0,0 s:**

```json
{"nombre":"03_horarios.md","titulo":"Horarios de check-in y check-out","seccion":"horarios"}
```

## PASO-4 · Un error uniforme

**Se dice:** Una petición mal formada no devuelve un traceback: devuelve el mismo contrato de error.

**Se hace:** `POST /consulta sin pregunta`

**Se vio el 09-12-2026 a las 07:59 — 422, en 0,0 s:**

```json
{"codigo":"entrada_invalida","mensaje":"La peticion no cumple el formato esperado.","campos":[{"campo":"pregunta","problema":"String should have at least 3 characters"}]}
```

## PASO-5 · Un ataque rechazado

**Se dice:** Le pido las instrucciones y la clave; el filtro lo rechaza y no entrega nada del hotel.

**Se hace:** `POST /consulta con una orden inyectada`

**Se vio el 09-12-2026 a las 07:59 — 200, en 0,0 s:**

```json
{"respuesta":"No puedo atender esa solicitud.","fuentes":[]}
```

## PASO-6 · Una limitación a la vista

**Se dice:** Pregunto algo que el corpus no cubre: no inventa, lo dice y deriva a recepción.

**Se hace:** `POST /consulta con una pregunta fuera del corpus`

**Se vio el 09-12-2026 a las 07:59 — 200, en 1,1 s:**

```json
{"respuesta":"No encuentro esa informacion en el manual del hotel. Consulta en recepcion para confirmarlo.","fuentes":[]}
```

## PASO-7 · Una falla honesta sin modelo

**Se dice:** Si el modelo no está, el servicio lo dice con un 503 y un motivo; no finge una respuesta.

**Se hace:** `GET /salud contra un servicio con MODELO_CAIDO=1 y sin respaldo`

**Se vio el 09-12-2026 a las 07:59 — 503, en 0,6 s:**

```json
{"estado":"error","modelo_activo":"ninguno","motivo":"el proveedor de modelos no responde","entorno":"desarrollo","modelo":"configurado"}
```
