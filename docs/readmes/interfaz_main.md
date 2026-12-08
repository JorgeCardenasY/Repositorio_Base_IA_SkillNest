# interfaz/main.py

**Ubicación:** [`interfaz/main.py`](../../interfaz/main.py)

## Qué hace

Es el segundo servicio de la composición: una interfaz web mínima que consulta la API del hotel como lo haría una persona de recepción. No reemplaza al servicio HTTP, lo usa desde fuera, por la red interna de Compose.

## Uso

```bash
# Dentro de la composición
docker compose up -d
# http://127.0.0.1:8080/

# En el equipo, apuntando a una API ya levantada
API_URL=http://127.0.0.1:8000 uvicorn main:app --app-dir interfaz --port 8080
```

| Método | Ruta | Qué devuelve |
| --- | --- | --- |
| GET | `/` | El formulario, con la dirección de la API que está usando |
| GET | `/preguntar` | La respuesta de la API y sus fuentes, o 502 si no la alcanza |
| GET | `/salud` | `estado`, `api` y `alcanzable` (lo usa el `HEALTHCHECK`) |

## Qué hace por dentro

1.- Lee `API_URL` al importar, con `http://api:8000` por omisión y sin barra final.</br>
2.- `GET /` devuelve el HTML del formulario con la dirección incrustada, para que se vea a quién está consultando.</br>
3.- `GET /preguntar` hace `POST {API_URL}/consulta` con la pregunta y devuelve `pregunta`, `respuesta` y `fuentes`.</br>
4.- `GET /salud` llama a `{API_URL}/salud` y publica `alcanzable`; si la llamada falla, responde 200 con `alcanzable: false`.</br>

## Qué recibe y qué devuelve

`/preguntar` recibe `texto` por la cadena de consulta y devuelve el diccionario con la respuesta y las fuentes, sin transformarlas. Cuando la API falla, devuelve 502 con un mensaje que dice qué mirar (`docker compose logs api`) y `fuentes` vacía.

## Ojo con

- **Nunca `localhost`**: dentro del contenedor, `localhost` es la propia interfaz. La dirección de la API es `http://api:8000`, el nombre del servicio en `compose.yaml`.
- `/salud` responde 200 aunque la API no esté: informa `alcanzable: false`. El `HEALTHCHECK` de la interfaz comprueba que **ella** esté viva; que la API esté viva lo garantiza `depends_on: service_healthy`.
- El 502 no es un error de la interfaz: es la forma de decir "la API no responde".
- `API_URL` se lee al importar: cambiarla exige reiniciar el proceso.

Atte.-</br>
_Jorge Cárdenas Yañez_
