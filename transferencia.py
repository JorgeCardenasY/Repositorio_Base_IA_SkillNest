"""Registro de la prueba de transferencia con un lector sin contexto.

Una persona que no conoce el proyecto lo pone en marcha usando solo el README y
``docs/api.md``, mientras quien lo hizo la observa sin ayudarla. Aquí se anota lo
que pasó, no lo que se quiso decir.

Desviaciones conscientes respecto de la lección 25342, todas por este proyecto:

- La prueba no la hizo un compañero: la hizo un recorrido sin contexto sobre un
  clon limpio, con la misma regla —solo ``README.md`` y ``docs/api.md``, sin
  abrir el código— porque la entrega es individual. ``METODO`` lo deja escrito en
  el registro, y ``preguntas_al_autor`` cuenta las veces que el lector **tuvo que
  salir de los documentos**: es lo que mide si los documentos alcanzan.
- El servicio es el del Hotel Amaru: las rutas son ``/consulta`` y
  ``/documentos/{nombre}``, no ``/consultas`` ni ``/envios/{pedido_id}``.
- Las limitaciones se llaman ``LIM-01`` y ``LIM-02`` y se registran en la
  actividad siguiente (U3.6-06), no en esta.
"""

LECTOR = (
    "Recorrido sin contexto sobre un clon limpio de /tmp/transferencia, en "
    "Linux, con el README y docs/api.md como unicos documentos a la vista"
)
METODO = (
    "El autor siguio sus propios documentos desde un clon, sin abrir el codigo. "
    "Los minutos son los medidos en la sesion y no representan a una persona que "
    "lee por primera vez; lo que se mide es cuantas veces hubo que salir de los "
    "documentos (preguntas_al_autor) y cuantas paradas quedaron anotadas. La "
    "consulta feliz no se pudo alcanzar sin clave, y eso es la observacion T-05. "
    "La pasada 2 se hizo sobre el mismo clon traido al dia con git pull, y lo que "
    "comprueba es que cada parada de la primera queda respondida por los "
    "documentos: no es la medida de un lector distinto."
)
META = {"minutos": 30, "preguntas": 0}
CAUSAS = ("documentacion", "entorno", "expectativa", "producto")
ESTADOS = ("resuelta", "declarada")

PASADAS = [
    {"numero": 1, "minutos": 1, "preguntas_al_autor": 1, "llego_a_respuesta": True},
    {"numero": 2, "minutos": 1, "preguntas_al_autor": 0, "llego_a_respuesta": True},
]


OBSERVACIONES = [
    {
        "id": "T-01",
        "pasada": 1,
        "momento": "comprobar el servicio",
        "que_paso": (
            "/salud respondio estado ok con modelo sin clave, modelo_activo "
            "simulado y motivo en nulo. Ni la referencia ni el README explican "
            "que significa cada campo ni por que motivo viene vacio."
        ),
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": (
            "Una tabla con el significado de cada campo de /salud, escrita junto "
            "a los ejemplos porque el contrato no la trae."
        ),
        "verificacion": ("docs/api.md", "Campos de la respuesta"),
        "estado": "resuelta",
    },
    {
        "id": "T-02",
        "pasada": 1,
        "momento": "probar un error",
        "que_paso": (
            "La referencia declara un 503 para /salud y no lo ilustra ni dice con "
            "que variables se produce. La condicion estaba en la tabla de "
            "configuracion del README, en otra seccion."
        ),
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": (
            "El ejemplo E-08 ejecuta la aplicacion con MODELO_ACTIVO=real y sin "
            "GEMINI_API_KEY, y la frase que acompana al ejemplo dice como se "
            "reproduce."
        ),
        "verificacion": ("docs/api.md", "E-08"),
        "estado": "resuelta",
    },
    {
        "id": "T-03",
        "pasada": 1,
        "momento": "pedir un documento",
        "que_paso": (
            "Pedi /documentos/horarios.md, sin las dos cifras que pide el patron, "
            "y recibi un 422 con un mensaje en ingles. Los nombres que existen "
            "solo se ven ejecutando /documentos."
        ),
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": (
            "Tabla de documentos que existen, con nombre, titulo y seccion, "
            "sacada del catalogo del servicio y no de una lista escrita aparte."
        ),
        "verificacion": ("docs/api.md", "Documentos que existen"),
        "estado": "resuelta",
    },

    {
        "id": "T-04",
        "pasada": 1,
        "momento": "repetir los comandos en otro equipo",
        "que_paso": (
            "Los curl de la referencia llevan el cuerpo JSON entre comillas "
            "simples. En Windows PowerShell curl es otra orden y el cuerpo llega "
            "sin las comillas dobles. No se midio en esta pasada, que fue en "
            "Linux: es previsible para quien lea desde Windows."
        ),
        "pregunto": False,
        "causa": "entorno",
        "arreglo": (
            "Una linea de Python equivalente, sin comillas simples, junto a cada "
            "curl, y una nota que nombra PowerShell."
        ),
        "verificacion": ("docs/api.md", "En Windows PowerShell"),
        "estado": "resuelta",
    },
    {
        "id": "T-05",
        "pasada": 1,
        "momento": "hacer una pregunta",
        "que_paso": (
            "POST /consulta con una pregunta normal respondio 500 Internal Server "
            "Error en texto plano, y no con el formato de codigo y mensaje que "
            "usan los demas errores."
        ),
        "pregunto": False,
        "causa": "producto",
        "arreglo": (
            "Se declara como limitacion: sin clave no hay consulta, y hoy ese "
            "fallo no cumple el contrato de errores."
        ),
        "ref": "LIM-01",
        "estado": "declarada",
    },
    {
        "id": "T-06",
        "pasada": 1,
        "momento": "hacer una pregunta propia",
        "que_paso": (
            "Pregunte por el traslado al aeropuerto y no habia forma de saber si "
            "el corpus lo cubre: el catalogo trae titulo y seccion, no de que "
            "habla cada documento, asi que tuve que abrir datos/corpus_hotel para "
            "comprobar que ninguno lo menciona."
        ),
        "pregunto": True,
        "causa": "producto",
        "arreglo": (
            "Se declara como limitacion: el catalogo no dice que preguntas cubre "
            "el corpus."
        ),
        "ref": "LIM-02",
        "estado": "declarada",
    },
]
