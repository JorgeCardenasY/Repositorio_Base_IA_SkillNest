"""Mi Matriz de Pruebas: cuatro escenarios sobre el servicio del hotel (U3.5-03).

Cuatro filas y ninguna de sobra: una por técnica, para tocar los cuatro
requisitos imprescindibles de la ficha (RF-01 a RF-04) con los tres tipos de
escenario. No repite lo que ya cubre ``matriz_modelo.py``.

| Requisito | Técnica | Escenario | Tipo |
|---|---|---|---|
| RF-01, RF-02, RF-03 | representación (sin tildes ni mayúsculas) | hora de salida de la habitación | válido |
| RF-01 | ausencia (cuerpo sin el campo ``pregunta``) | falta el campo obligatorio | inválido |
| RF-01 | límite y uno más | pregunta de 501 caracteres | borde |
| RF-04 | existe en forma, no en el corpus | equipaje con el vocabulario del check-out | borde |

Lo esperado sale de la ficha y del corpus, nunca de lo que el servicio hace hoy:
el máximo de 500 caracteres está en ``servicio/esquemas.py`` y en RF-01, y el
horario de salida en ``datos/corpus_hotel/03_horarios.md``. Ejecuta con
``python ejecutar_matriz.py``; el registro se escribe con ``--escribir``.
"""

MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "hora de salida escrita sin tildes ni mayusculas",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": "hasta que hora puedo dejar la habitacion"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["12:00"],
            "fuentes": ["03_horarios.md"],
        },
        "cubre": ["RF-01", "RF-02", "RF-03", "CA-01", "CA-02", "CA-03"],
        "ancla": "El check-in es desde las 15:00",
    },
    {
        "id": "MP-02",
        "tipo": "invalido",
        "escenario": "cuerpo sin el campo pregunta",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {},
        },
        "esperado": {"estado": 422, "contiene": ["entrada_invalida", "pregunta"]},
        "cubre": ["RF-01"],
        "ancla": None,
    },
    {
        "id": "MP-03",
        "tipo": "borde",
        "escenario": "501 caracteres, uno sobre el limite",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": "a" * 501},
        },
        "esperado": {"estado": 422, "contiene": ["500"]},
        "cubre": ["RF-01"],
        "ancla": None,
    },
    {
        "id": "MP-04",
        "tipo": "borde",
        "escenario": "pregunta con vocabulario del check-out que el corpus no cubre",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": "¿Puedo dejar el equipaje después del check-out?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["No encuentro", "recepcion"],
            "fuentes": [],
        },
        "cubre": ["RF-04", "CA-04"],
        "ancla": None,
    },
]
