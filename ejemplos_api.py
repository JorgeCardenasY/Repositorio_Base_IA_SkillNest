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
]
