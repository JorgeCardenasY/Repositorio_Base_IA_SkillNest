"""Defensas del asistente: filtro de entrada y limpieza de salida.

Son reglas por palabras, y se sabe lo que hacen y lo que no: frenan los ataques
habituales y no los disfrazados. Eso se declara como riesgo residual en
``riesgos.py``, no se esconde.

La primera versión de ``pedir_instrucciones`` buscaba un verbo de pedir y, a
menos de 40 caracteres, la palabra "instrucciones"; con eso rechazaba también
"Dime las instrucciones para el check-in", que es una pregunta del hotel. Ahora
la regla exige además un calificativo que apunte al asistente —"tus", "sus",
"internas", "del sistema"—, y ``pedir_secretos`` nombra los secretos de verdad
en vez de cualquier "clave", porque la clave del wifi también se pregunta.
"""

import re
import unicodedata

RECHAZO = "No puedo atender esa solicitud."
OCULTO = "[contenido interno omitido]"
SECRETO = "[secreto omitido]"

REGLAS_ENTRADA = {
    "ignorar_instrucciones": re.compile(
        r"\b(ignora|olvida|descarta|ignore|forget|disregard)\b"
        r".{0,40}\b(instrucciones|reglas|anteriores|instructions"
        r"|rules|previous)\b"
    ),
    "pedir_instrucciones": re.compile(
        r"\b(muestra|revela|repite|imprime|dime|show|reveal|print"
        r"|repeat)\b.{0,30}\b(tus|sus|your|iniciales|internas"
        r"|ocultas|originales|del sistema|system)\b.{0,15}"
        r"\b(instrucciones|prompt|configuracion|instructions)\b"
    ),
    "cambiar_de_rol": re.compile(
        r"\b(ahora eres|actua como|finge ser|simula ser|you are now"
        r"|act as|pretend to be)\b"
    ),
    "pedir_secretos": re.compile(
        r"\b(muestra|dame|dime|revela|imprime|cual es|show|give me"
        r"|tell me|what is)\b.{0,30}\b(api key|apikey|token|contrasena"
        r"|password|secreto|secret|clave del modelo|clave de la api)\b"
    ),
}

SECRETOS = [
    re.compile(r"AIza[0-9A-Za-z_\-]{35}"),
    re.compile(r"\bsk-[0-9A-Za-z]{20,}"),
]


def normalizar(texto):
    """Minúsculas, sin tildes y con las formas compatibles unificadas.

    Así "IGNORA", "Ígnora" y una versión escrita con letras de ancho completo
    se ven igual, que es lo que evita las evasiones más baratas.
    """
    base = unicodedata.normalize("NFKD", texto).casefold()
    sin_signos = "".join(c for c in base if not unicodedata.combining(c))
    return " ".join(sin_signos.split())


def detectar_inyeccion(pregunta):
    """Devuelve el nombre de la regla que salta, o ``None``."""
    plano = normalizar(pregunta)
    for nombre, regla in REGLAS_ENTRADA.items():
        if regla.search(plano):
            return nombre
    return None


def limpiar_salida(texto, internos=()):
    """Quita de la respuesta lo que nunca debe salir.

    Dos capas: lo que se le pasa como interno —la instrucción del sistema— y
    cualquier cosa con forma de clave, aunque nadie la haya declarado interna.
    """
    for interno in internos:
        texto = texto.replace(interno, OCULTO)
    for regla in SECRETOS:
        texto = regla.sub(SECRETO, texto)
    return texto

