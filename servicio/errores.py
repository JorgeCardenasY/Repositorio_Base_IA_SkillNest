"""Un único formato de error para todo el servicio.

Un programa compara ``codigo``; una persona lee ``mensaje``; en los 422 se
agrega ``campos`` con el nombre del campo y el problema, nunca el valor
recibido. El detalle de una excepción no sale del servidor: se queda en el log.
"""

import logging

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger("servicio")

CODIGOS = {
    404: "no_encontrado",
    405: "metodo_no_permitido",
}


def error(estado: int, codigo: str, mensaje: str, **extra) -> JSONResponse:
    """El molde común: estado HTTP y cuerpo con codigo y mensaje."""
    contenido = {"codigo": codigo, "mensaje": mensaje, **extra}
    return JSONResponse(status_code=estado, content=contenido)


async def entrada_invalida(request, exc):
    """422: la entrada no cumple el contrato de esquemas.py."""
    campos = []
    for detalle in exc.errors():
        # Las posiciones numéricas se descartan: un cuerpo que no es JSON queda
        # como "cuerpo" y no como un número suelto sin significado.
        partes = [parte for parte in detalle["loc"][1:] if isinstance(parte, str)]
        campos.append(
            {
                "campo": ".".join(partes) or "cuerpo",
                "problema": detalle["msg"],
            }
        )
    return error(
        422,
        "entrada_invalida",
        "La peticion no cumple el formato esperado.",
        campos=campos,
    )


async def error_http(request, exc):
    """404, 405 y cualquier otro estado que lance una ruta."""
    codigo = CODIGOS.get(exc.status_code, f"http_{exc.status_code}")
    return error(exc.status_code, codigo, str(exc.detail))


async def error_interno(request, exc):
    """500: el cliente recibe un mensaje genérico y el detalle va al log."""
    logger.error(
        "error interno en %s %s: %s",
        request.method,
        request.url.path,
        type(exc).__name__,
    )
    return error(500, "error_interno", "Ocurrio un error inesperado.")


def registrar(app) -> None:
    """Registra los tres manejadores; se llama justo después de crear la app."""
    app.add_exception_handler(RequestValidationError, entrada_invalida)
    app.add_exception_handler(StarletteHTTPException, error_http)
    app.add_exception_handler(Exception, error_interno)
