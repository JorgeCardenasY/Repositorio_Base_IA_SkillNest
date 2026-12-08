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


def usar_modelo_simulado() -> bool:
    """True si la cadena debe responder con el doble en vez del modelo real.

    Dos casos lo activan: la variable ``MODELO_SIMULADO`` está en marcha —lo que
    hace determinista la corrida de escenarios de U3.4-04— o no hay clave de
    modelo. Sin clave el servicio responde con el doble en lugar de fallar:
    ``/salud`` ya informa ``sin clave`` y el sitio sigue contestando, que es lo
    que permite revisar el proyecto sin credenciales.
    """
    marcador = os.environ.get("MODELO_SIMULADO", "").strip().lower()
    if marcador in ("1", "si", "sí", "true"):
        return True
    return not modelo_configurado()
