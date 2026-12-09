"""La configuración del servicio, leída del entorno cuando se necesita.

Nada se lee al importar el módulo. Si la clave se leyera en una línea suelta al
principio del archivo, el servicio no arrancaría en ningún equipo sin esa
variable: ni ``/docs`` ni ``/salud`` responderían, y quien revise el proyecto
sin clave solo vería un error. Por eso la lectura vive dentro de funciones.

La diferencia entre lo que hay aquí importa:

- ``entorno()`` es **configuración**: no es secreto y tiene valor por omisión.
- ``modelo_configurado()`` informa si hay clave, sin decir cuál.
- ``clave_modelo()`` es la única que entrega el secreto, y falla con un mensaje
  claro si falta. No tiene valor por omisión porque no existe un valor
  razonable para un secreto.
"""

import os


class ConfiguracionIncompleta(Exception):
    """Falta una variable de entorno obligatoria."""


def entorno() -> str:
    """Dato de configuración: no es secreto y tiene valor por omisión."""
    return os.environ.get("ENTORNO", "desarrollo")


def modelo_configurado() -> bool:
    """True si hay clave de modelo en el entorno; nunca revela su valor."""
    return bool(os.environ.get("GEMINI_API_KEY"))


def clave_modelo() -> str:
    """Devuelve la clave solo cuando se necesita, nunca al importar."""
    clave = os.environ.get("GEMINI_API_KEY")
    if not clave:
        raise ConfiguracionIncompleta(
            "Falta la variable de entorno GEMINI_API_KEY."
        )
    return clave


def modelo_pedido() -> str:
    """Qué modelo se quiere: ``"simulado"`` (por omisión) o ``"real"``.

    ``MODELO`` sigue siendo el nombre del modelo de Gemini (lo usan los scripts
    del Módulo 2), así que la elección tiene su propia variable: reutilizar
    ``MODELO`` para dos cosas distintas habría roto el resto del repositorio.
    """
    return os.environ.get("MODELO_ACTIVO", "simulado").strip().lower()


def respaldo_permitido() -> bool:
    """El respaldo solo se activa si alguien lo permite a propósito."""
    return os.environ.get("PERMITIR_RESPALDO", "0").strip() == "1"


def modelo_caido() -> bool:
    """Simula que el proveedor no responde, para la demostración del respaldo.

    Es la forma de reproducir "se agotó la cuota" con la clave presente: sin
    clave, además, fallarían los embeddings de la recuperación, y entonces el
    experimento mediría dos piezas incompletas a la vez.
    """
    return os.environ.get("MODELO_CAIDO", "0").strip() == "1"
