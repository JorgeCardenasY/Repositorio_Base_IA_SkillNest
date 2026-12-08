"""Interfaz web mínima del Hotel Amaru (U3.3-05).

Es el segundo servicio de la composición: no reemplaza al servicio HTTP, lo
prueba desde fuera, como lo haría una persona de recepción. Habla con la API por
la red interna de Compose usando el nombre del servicio (``http://api:8000``),
nunca ``localhost``: dentro del contenedor de la interfaz, ``localhost`` es el
propio contenedor.

Rutas:
    GET /               el formulario, con las preguntas de ejemplo del corpus
    GET /preguntar      llama a la API y devuelve su respuesta y sus fuentes
    GET /salud          ok + si la API es alcanzable (lo usa el HEALTHCHECK)

La dirección de la API se lee de ``API_URL``; por omisión, la de la composición.
"""

import os

import httpx2
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse

API_URL = os.environ.get("API_URL", "http://api:8000").rstrip("/")

PAGINA = """<!doctype html>
<html lang="es">
<head><meta charset="utf-8"><title>Hotel Amaru — consultas</title></head>
<body>
  <h1>Hotel Amaru</h1>
  <p>Preguntas sobre el manual del hotel. La API está en <code>{api}</code>.</p>
  <form action="/preguntar" method="get">
    <input name="texto" size="60" value="¿A qué hora puedo hacer el check-in?">
    <button>Preguntar</button>
  </form>
</body>
</html>"""

app = FastAPI(
    title="Interfaz del Hotel Amaru",
    description="Formulario mínimo que consulta la API del hotel por la red interna.",
    version="0.1",
)


@app.get("/", response_class=HTMLResponse, summary="Formulario de consultas")
def inicio():
    """Devuelve el formulario con la dirección de la API que está usando."""
    return PAGINA.format(api=API_URL)


@app.get("/salud", summary="Salud de la interfaz")
def salud():
    """Informa si la interfaz alcanza la API por el nombre del servicio."""
    try:
        respuesta = httpx2.get(f"{API_URL}/salud", timeout=5)
        alcanzable = respuesta.status_code == 200
    except httpx2.HTTPError:
        alcanzable = False
    return {"estado": "ok", "api": API_URL, "alcanzable": alcanzable}


@app.get("/preguntar", summary="Consulta a la API del hotel")
def preguntar(texto: str = "¿A qué hora puedo hacer el check-in?"):
    """Envía la pregunta a la API y devuelve su respuesta con las fuentes."""
    try:
        respuesta = httpx2.post(f"{API_URL}/consulta", json={"pregunta": texto}, timeout=60)
    except httpx2.HTTPError:
        return JSONResponse(
            status_code=502,
            content={
                "respuesta": "La API no está disponible. Revisa `docker compose logs api`.",
                "fuentes": [],
            },
        )

    if respuesta.status_code != 200:
        # Se reenvía el estado real de la API: un 422 de validación no es un
        # 502 de pasarela, y decir "la API no está disponible" cuando sí lo está
        # manda a revisar la red en lugar del cuerpo de la petición.
        return JSONResponse(
            status_code=respuesta.status_code, content=respuesta.json()
        )

    datos = respuesta.json()
    return {"pregunta": texto, "respuesta": datos["respuesta"], "fuentes": datos["fuentes"]}
