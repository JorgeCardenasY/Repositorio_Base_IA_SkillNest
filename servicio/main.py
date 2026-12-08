"""La capa HTTP del asistente del Hotel Amaru.

Aquí no hay lógica de negocio: cada endpoint recibe datos ya validados, llama a
una función de ``logica.py`` y devuelve el resultado con la forma del modelo.
Si un endpoint empieza a crecer, lo que lo hace crecer pertenece a logica.py.

Arranque:
    uvicorn servicio.main:app --reload
"""

from fastapi import FastAPI, HTTPException, Path

from servicio import config, logica
from servicio.errores import registrar
from servicio.esquemas import Consulta, Documento, Error, Respuesta, Salud

app = FastAPI(
    title="Asistente del Hotel Amaru",
    version="0.1.0",
    description=(
        "Responde las dudas del alojamiento con la informacion operativa del "
        "hotel y cita el documento del que sale cada dato."
    ),
)

# Después de crear la app: engancha los 422, 404, 405 y 500 al formato común.
registrar(app)

RESPUESTAS_ERROR = {
    422: {"model": Error, "description": "La entrada no cumple el formato esperado."},
    500: {"model": Error, "description": "Error inesperado del servidor."},
}
RESPUESTAS_DOCUMENTO = {
    404: {"model": Error, "description": "El documento no existe en el corpus."},
    422: {"model": Error, "description": "El nombre no tiene el formato del corpus."},
}


@app.get("/salud", response_model=Salud, summary="Comprobacion de salud", tags=["servicio"])
def salud():
    """Responde ok e informa entorno y si hay clave, nunca la clave."""
    modelo = "configurado" if config.modelo_configurado() else "sin clave"
    return {"estado": "ok", "entorno": config.entorno(), "modelo": modelo}


@app.post(
    "/consulta",
    response_model=Respuesta,
    summary="Responde una duda del huesped",
    tags=["consultas"],
    responses=RESPUESTAS_ERROR,
)
def consulta(datos: Consulta):
    """Recibe la pregunta validada y devuelve la respuesta con sus fuentes."""
    return logica.responder(datos.pregunta)


@app.get(
    "/documentos",
    response_model=list[Documento],
    summary="Lista el corpus disponible",
    tags=["corpus"],
)
def documentos():
    """Devuelve el catálogo de documentos que respaldan las respuestas."""
    return logica.listar_documentos()


@app.get(
    "/documentos/{nombre}",
    response_model=Documento,
    summary="Devuelve un documento del corpus",
    tags=["corpus"],
    responses=RESPUESTAS_DOCUMENTO,
)
def documento(
    nombre: str = Path(
        pattern=r"^\d{2}_[a-z_]+\.md$",
        description="Nombre del documento, con el formato del corpus: 03_horarios.md",
    )
):
    """Busca el documento en el catálogo; si no está, responde 404."""
    encontrado = logica.documento(nombre)
    if encontrado is None:
        raise HTTPException(
            status_code=404,
            detail=f"No existe el documento '{nombre}' en el corpus del hotel.",
        )
    return encontrado
