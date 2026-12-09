"""Ejemplos que ilustran la API. Se ejecutan al generar ``docs/api.md``.

Cada ejemplo es una petición real: la respuesta que aparece en la documentación
es la que el servicio devuelve, no una que se escribió a mano. Por eso aquí solo
hay peticiones; ninguna respuesta se guarda.

Los siete cubren las cuatro operaciones y cada tipo de error que el servicio
declara. La única que no tiene ejemplo de éxito es ``POST /consulta``: responder
200 exige ``GEMINI_API_KEY`` y el índice de ``vectorstore/``, así que un ejemplo
así cambiaría según la máquina y la documentación dejaría de poder comprobarse.
Se documenta con dos 422, que no dependen de la clave, y el generador lo avisa
en la sección de esa operación.
"""

EJEMPLOS = [
    {
        "id": "E-01",
        "titulo": "El servicio esta atendiendo",
        "metodo": "GET",
        "ruta": "/salud",
    },
    {
        "id": "E-02",
        "titulo": "El corpus que respalda las respuestas",
        "metodo": "GET",
        "ruta": "/documentos",
    },
    {
        "id": "E-03",
        "titulo": "Un documento que existe",
        "metodo": "GET",
        "ruta": "/documentos/03_horarios.md",
    },
    {
        "id": "E-04",
        "titulo": "Un documento con formato valido que no existe",
        "metodo": "GET",
        "ruta": "/documentos/99_inventado.md",
    },
    {
        "id": "E-05",
        "titulo": "Un nombre que no tiene el formato del corpus",
        "metodo": "GET",
        "ruta": "/documentos/1001",
    },
    {
        "id": "E-06",
        "titulo": "El campo pregunta escrito en otro idioma",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {"question": "A que hora es el check-in?"},
    },
    {
        "id": "E-07",
        "titulo": "Una pregunta demasiado corta",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {"pregunta": "ok"},
    },
    {
        "id": "E-08",
        "titulo": "El servicio pide un modelo que no esta disponible",
        "metodo": "GET",
        "ruta": "/salud",
        "entorno": {
            "GEMINI_API_KEY": None,
            "MODELO_ACTIVO": "real",
            "PERMITIR_RESPALDO": "0",
        },
    },
]

# Qué significa cada campo de la respuesta de /salud. El contrato declara los
# nombres y los tipos, no qué quieren decir, así que esta tabla se escribe a mano
# aquí y el generador la copia a la referencia (T-01 de la prueba de
# transferencia).
SALUD_CAMPOS = {
    "estado": "`ok` si hay un modelo que puede atender; `error` si no hay ninguno.",
    "entorno": "Valor de `ENTORNO`: `desarrollo` o `produccion`.",
    "modelo": "`configurado` si hay `GEMINI_API_KEY`; `sin clave` si no la hay.",
    "modelo_activo": (
        "Quién atiende ahora: `simulado`, `real`, `respaldo` o `ninguno`. "
        "`simulado` y `respaldo` no gastan cuota."
    ),
    "motivo": "Solo cuando `estado` es `error`: por qué no hay modelo, sin la clave.",
}

