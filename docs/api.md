# Referencia de la API

Asistente del Hotel Amaru, versión 0.1.0.

Responde las dudas del alojamiento con la informacion operativa del hotel y cita el documento del que sale cada dato.

Generado por `generar_api_md.py`: cada respuesta es la que el servicio devuelve. No se edita a mano.

Dirección base: http://127.0.0.1:8000

## GET /salud

Comprobacion de salud.

Responde ok e informa entorno, si hay clave y qué modelo atiende.

Si no hay ningún modelo disponible y nadie permitió el respaldo, responde
503 con el motivo: el control de salud de Docker marcará el contenedor como
no sano, que es exactamente lo que debe pasar cuando falta una pieza.

**Campos de la respuesta**

| Campo | Significado |
|-------|-------------|
| `estado` | `ok` si hay un modelo que puede atender; `error` si no hay ninguno. |
| `entorno` | Valor de `ENTORNO`: `desarrollo` o `produccion`. |
| `modelo` | `configurado` si hay `GEMINI_API_KEY`; `sin clave` si no la hay. |
| `modelo_activo` | Quién atiende ahora: `simulado`, `real`, `respaldo` o `ninguno`. `simulado` y `respaldo` no gastan cuota. |
| `motivo` | Solo cuando `estado` es `error`: por qué no hay modelo, sin la clave. |

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 503 | No hay modelo disponible. |

**Ejemplos**

#### E-01. El servicio esta atendiendo

```
curl -s http://127.0.0.1:8000/salud
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/salud'); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "estado": "ok",
  "entorno": "desarrollo",
  "modelo": "configurado",
  "modelo_activo": "simulado",
  "motivo": null
}
```

#### E-08. El servicio pide un modelo que no esta disponible

Se obtiene arrancando el servicio sin `GEMINI_API_KEY`, con `MODELO_ACTIVO=real` y con `PERMITIR_RESPALDO=0`.

```
curl -s http://127.0.0.1:8000/salud
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/salud'); print(r.status_code, r.json())"
```

Respuesta: estado **503**.

```json
{
  "estado": "error",
  "modelo_activo": "ninguno",
  "motivo": "falta GEMINI_API_KEY",
  "entorno": "desarrollo",
  "modelo": "sin clave"
}
```

## POST /consulta

Responde una duda del huesped.

Recibe la pregunta validada y devuelve la respuesta con sus fuentes.

> El caso de éxito de esta operación necesita `GEMINI_API_KEY` y el índice de `vectorstore/`; sin ellos no se puede ejecutar, así que aquí se documentan sus errores de validación, que no dependen de la clave.

**Cuerpo (JSON)**

| Campo | Regla | Descripción |
|-------|-------|-------------|
| `pregunta` | 3 a 500 caracteres | Pregunta escrita por el huésped. Los espacios de los extremos se descartan, así que una pregunta de solo espacios se rechaza. |

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 422 | La entrada no cumple el formato esperado. |
| 500 | Error inesperado del servidor. |

**Ejemplos**

#### E-06. El campo pregunta escrito en otro idioma

```
curl -s -X POST http://127.0.0.1:8000/consulta \
  -H "Content-Type: application/json" \
  -d '{"question": "A que hora es el check-in?"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/consulta', json={'question': 'A que hora es el check-in?'}); print(r.status_code, r.json())"
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La peticion no cumple el formato esperado.",
  "campos": [
    {
      "campo": "pregunta",
      "problema": "Field required"
    }
  ]
}
```

#### E-07. Una pregunta demasiado corta

```
curl -s -X POST http://127.0.0.1:8000/consulta \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "ok"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/consulta', json={'pregunta': 'ok'}); print(r.status_code, r.json())"
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La peticion no cumple el formato esperado.",
  "campos": [
    {
      "campo": "pregunta",
      "problema": "String should have at least 3 characters"
    }
  ]
}
```

## GET /documentos

Lista el corpus disponible.

Devuelve el catálogo de documentos que respaldan las respuestas.

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |

**Ejemplos**

#### E-02. El corpus que respalda las respuestas

```
curl -s http://127.0.0.1:8000/documentos
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/documentos'); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
[
  {
    "nombre": "01_habitaciones.md",
    "titulo": "Tipos de habitación",
    "seccion": "habitaciones"
  },
  {
    "nombre": "02_ubicacion_contacto.md",
    "titulo": "Ubicación y contacto",
    "seccion": "ubicacion"
  },
  {
    "nombre": "03_horarios.md",
    "titulo": "Horarios de check-in y check-out",
    "seccion": "horarios"
  },
  {
    "nombre": "04_restaurant_eventos.md",
    "titulo": "Restaurant y salones de eventos",
    "seccion": "servicios"
  },
  {
    "nombre": "05_cliente_reintentos.md",
    "titulo": "Reintentos y clasificación de errores del cliente",
    "seccion": "cliente"
  },
  {
    "nombre": "06_costo_consumo.md",
    "titulo": "Cálculo de costo y consumo de tokens",
    "seccion": "costo"
  },
  {
    "nombre": "07_supervision.md",
    "titulo": "Supervisión humana antes de activar un prompt",
    "seccion": "supervision"
  },
  {
    "nombre": "08_pruebas.md",
    "titulo": "Qué cubren las pruebas del proyecto",
    "seccion": "pruebas"
  },
  {
    "nombre": "09_indice.md",
    "titulo": "Cómo se indexa y se guarda el corpus",
    "seccion": "indice"
  },
  {
    "nombre": "10_privacidad_logs.md",
    "titulo": "Logs, datos personales y defensa ante inyección",
    "seccion": "privacidad"
  }
]
```

## GET /documentos/{nombre}

Devuelve un documento del corpus.

Busca el documento en el catálogo; si no está, responde 404.

**Parámetro de ruta**

| Nombre | Regla | Descripción |
|--------|-------|-------------|
| `nombre` | formato `^\d{2}_[a-z_]+\.md$` | Nombre del documento, con el formato del corpus: 03_horarios.md |

**Documentos que existen**

| Nombre | Título | Sección |
|--------|--------|---------|
| `01_habitaciones.md` | Tipos de habitación | habitaciones |
| `02_ubicacion_contacto.md` | Ubicación y contacto | ubicacion |
| `03_horarios.md` | Horarios de check-in y check-out | horarios |
| `04_restaurant_eventos.md` | Restaurant y salones de eventos | servicios |
| `05_cliente_reintentos.md` | Reintentos y clasificación de errores del cliente | cliente |
| `06_costo_consumo.md` | Cálculo de costo y consumo de tokens | costo |
| `07_supervision.md` | Supervisión humana antes de activar un prompt | supervision |
| `08_pruebas.md` | Qué cubren las pruebas del proyecto | pruebas |
| `09_indice.md` | Cómo se indexa y se guarda el corpus | indice |
| `10_privacidad_logs.md` | Logs, datos personales y defensa ante inyección | privacidad |

Un nombre con el formato correcto que no esté en la tabla responde 404; uno con otro formato responde 422.

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 404 | El documento no existe en el corpus. |
| 422 | El nombre no tiene el formato del corpus. |

**Ejemplos**

#### E-03. Un documento que existe

```
curl -s http://127.0.0.1:8000/documentos/03_horarios.md
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/documentos/03_horarios.md'); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "nombre": "03_horarios.md",
  "titulo": "Horarios de check-in y check-out",
  "seccion": "horarios"
}
```

#### E-04. Un documento con formato valido que no existe

```
curl -s http://127.0.0.1:8000/documentos/99_inventado.md
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/documentos/99_inventado.md'); print(r.status_code, r.json())"
```

Respuesta: estado **404**.

```json
{
  "codigo": "no_encontrado",
  "mensaje": "No existe el documento '99_inventado.md' en el corpus del hotel."
}
```

#### E-05. Un nombre que no tiene el formato del corpus

```
curl -s http://127.0.0.1:8000/documentos/1001
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/documentos/1001'); print(r.status_code, r.json())"
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La peticion no cumple el formato esperado.",
  "campos": [
    {
      "campo": "nombre",
      "problema": "String should match pattern '^\\d{2}_[a-z_]+\\.md$'"
    }
  ]
}
```

## Formato de los errores

Todos los errores del servicio tienen la misma forma:

| Campo | Descripción |
|-------|-------------|
| `codigo` | Código estable que un programa puede comparar. |
| `mensaje` | Explicación legible para una persona. |
| `campos` | Solo en los 422: qué campo falló y por qué. |
