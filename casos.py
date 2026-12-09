"""Tabla de casos de prueba del servicio del hotel.

Cada caso es una petición con una expectativa: método, ruta, cuerpo si hay,
estado esperado y un fragmento que debe aparecer en la respuesta. Los
identificadores V- son casos válidos y los I- inválidos.

El campo "contiene" no compara la respuesta completa, solo el fragmento que es
la señal del comportamiento: el horario, la lista vacía de fuentes, el código de
error. Una frase entera rompería la prueba con el primer cambio de redacción.

La misma tabla la usan las tres herramientas del repositorio: pytest, el
cliente HTTP externo y registrar_pruebas.py. Por eso los casos son datos y no
código repetido en cada script.
"""

LARGA = "a" * 600

CASOS = [
    # --- Válidos: el servicio responde lo que debe responder ---
    {
        "id": "V-01",
        "descripcion": "consulta con respuesta en el corpus",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {"pregunta": "¿A qué hora puedo hacer el check-in?"},
        "estado": 200,
        "contiene": "15:00",
    },
    {
        "id": "V-02",
        "descripcion": "consulta que el corpus no cubre",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {"pregunta": "¿Tienen servicio de traslado al aeropuerto?"},
        "estado": 200,
        "contiene": '"fuentes":[]',
    },
    {
        "id": "V-03",
        "descripcion": "comprobacion de salud",
        "metodo": "GET",
        "ruta": "/salud",
        "estado": 200,
        "contiene": "ok",
    },
    {
        "id": "V-04",
        "descripcion": "catalogo del corpus",
        "metodo": "GET",
        "ruta": "/documentos",
        "estado": 200,
        "contiene": "03_horarios.md",
    },
    {
        "id": "V-05",
        "descripcion": "un documento concreto del corpus",
        "metodo": "GET",
        "ruta": "/documentos/03_horarios.md",
        "estado": 200,
        "contiene": "Horarios de check-in",
    },
    # --- Inválidos: el servicio rechaza con el estado y el código correctos ---
    {
        "id": "I-01",
        "descripcion": "falta el campo pregunta",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {},
        "estado": 422,
        "contiene": "entrada_invalida",
    },
    {
        "id": "I-02",
        "descripcion": "pregunta vacia",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {"pregunta": ""},
        "estado": 422,
        "contiene": "at least 3 characters",
    },
    {
        "id": "I-03",
        "descripcion": "pregunta solo con espacios",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {"pregunta": "   "},
        "estado": 422,
        "contiene": "at least 3 characters",
    },
    {
        "id": "I-04",
        "descripcion": "pregunta de 600 caracteres",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {"pregunta": LARGA},
        "estado": 422,
        "contiene": "at most 500 characters",
    },
    {
        "id": "I-05",
        "descripcion": "pregunta con tipo incorrecto",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {"pregunta": 123},
        "estado": 422,
        "contiene": "valid string",
    },
    {
        "id": "I-06",
        "descripcion": "cuerpo que no es JSON valido",
        "metodo": "POST",
        "ruta": "/consulta",
        "contenido": '{"pregunta": ',
        "estado": 422,
        "contiene": "JSON decode error",
    },
    {
        "id": "I-07",
        "descripcion": "nombre de documento mal formado",
        "metodo": "GET",
        "ruta": "/documentos/ABC",
        "estado": 422,
        "contiene": "nombre",
    },
    {
        "id": "I-08",
        "descripcion": "documento que no existe en el corpus",
        "metodo": "GET",
        "ruta": "/documentos/99_inexistente.md",
        "estado": 404,
        "contiene": "no_encontrado",
    },
    {
        "id": "I-09",
        "descripcion": "metodo no permitido",
        "metodo": "GET",
        "ruta": "/consulta",
        "estado": 405,
        "contiene": "metodo_no_permitido",
    },
    {
        "id": "I-10",
        "descripcion": "ruta que no existe",
        "metodo": "GET",
        "ruta": "/ruta-inexistente",
        "estado": 404,
        "contiene": "no_encontrado",
    },
]


def ejecutar_caso(cliente, caso):
    """Envia el caso con cualquier cliente que tenga .request().

    Sirve igual para el cliente de pruebas de FastAPI, que llama a la
    aplicación sin servidor, y para el cliente HTTP real de httpx2.
    """
    if "contenido" in caso:
        r = cliente.request(
            caso["metodo"],
            caso["ruta"],
            content=caso["contenido"],
            headers={"Content-Type": "application/json"},
        )
    else:
        r = cliente.request(
            caso["metodo"], caso["ruta"], json=caso.get("json")
        )
    ok = r.status_code == caso["estado"] and caso["contiene"] in r.text
    return ok, r.status_code, r.text
