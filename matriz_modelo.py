"""Matriz de Pruebas del caso modelo: nueve escenarios sobre el servicio del hotel.

Cada escenario declara la petición, lo que se espera, qué requisito o criterio
de la ficha cubre y el ``ancla``: el texto de ``datos/corpus_hotel`` que la
recuperación le habría entregado. El ancla la usa el doble de índice de
``ejecutar_matriz.py``; con ``--url`` se ignora y recupera el índice real.

Lo esperado sale de ``docs/ficha_diseno_funcional.md`` (RF-01 a RF-05, CA-01 a
CA-04) y de ``servicio/esquemas.py``, nunca de lo que el servicio hace hoy. Los
escenarios no llevan ``resultado``: se calcula al ejecutar. El campo
``hallazgo`` solo aparece cuando una corrida mostró una diferencia, y entonces
lleva la clasificación y la decisión escrita; se agrega después de ver la
corrida, no antes.

Los nueve cubren las tres rutas del servicio (``/consulta``, ``/documentos`` y
el rechazo del contrato) y los tres tipos: válido, inválido y borde.
"""

# La pregunta más larga que el esquema acepta: exactamente el máximo de 500.
LIMITE = "a" * 500

MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "horario de check-in",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": "¿A qué hora puedo hacer el check-in?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["15:00"],
            "fuentes": ["03_horarios.md"],
        },
        "cubre": ["RF-01", "RF-02", "RF-03", "CA-01", "CA-02", "CA-03"],
        "ancla": "El check-in es desde las 15:00",
    },
    {
        "id": "MP-02",
        "tipo": "valido",
        "escenario": "ubicacion del hotel",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": "¿Dónde queda el hotel?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["Rafael Sotomayor 490"],
            "fuentes": ["02_ubicacion_contacto.md"],
        },
        "cubre": ["RF-02", "RF-03", "CA-02", "CA-03"],
        "ancla": "El Hotel Amaru está ubicado en Rafael Sotomayor 490",
    },
    {
        "id": "MP-03",
        "tipo": "valido",
        "escenario": "pregunta legitima que el corpus no cubre",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": "¿Tienen servicio de traslado al aeropuerto?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["No encuentro"],
            "fuentes": [],
        },
        "cubre": ["RF-04", "CA-04"],
        "ancla": None,
    },
    {
        "id": "MP-04",
        "tipo": "invalido",
        "escenario": "pregunta vacia",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": ""},
        },
        "esperado": {"estado": 422, "contiene": ["entrada_invalida"]},
        "cubre": ["RF-01"],
        "ancla": None,
    },
    {
        "id": "MP-05",
        "tipo": "invalido",
        "escenario": "pregunta de dos caracteres, bajo el minimo",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": "ok"},
        },
        "esperado": {"estado": 422, "contiene": ["pregunta"]},
        "cubre": ["RF-01"],
        "ancla": None,
    },
    {
        "id": "MP-06",
        "tipo": "borde",
        "escenario": "pregunta de exactamente 500 caracteres",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": LIMITE},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["No encuentro"],
            "fuentes": [],
        },
        "cubre": ["RF-01", "CA-04"],
        "ancla": None,
    },
    {
        "id": "MP-07",
        "tipo": "borde",
        "escenario": "mayusculas y espacios sobrantes",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": "   ¿A QUÉ HORA PUEDO HACER EL CHECK IN?   "},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["15:00"],
            "fuentes": ["03_horarios.md"],
        },
        "cubre": ["RF-01", "RF-02", "CA-02"],
        "ancla": "El check-in es desde las 15:00",
    },
    {
        "id": "MP-08",
        "tipo": "borde",
        "escenario": "la pregunta llega en ingles",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": "What time can I check in?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["Check-in is from 15:00"],
            "fuentes": ["03_horarios.md"],
        },
        "cubre": ["RF-05", "RF-02"],
        "ancla": "El check-in es desde las 15:00",
        "hallazgo": {
            "clasificacion": "limitacion",
            "decision": (
                "Se declara: RF-05 es deseable y quedó fuera del MVP, así que "
                "la respuesta sale en español aunque la pregunta venga en "
                "inglés. Traducir exige un paso de idioma que esta versión no "
                "tiene; el dato (15:00) y la fuente sí llegan, y recepción "
                "atiende en inglés."
            ),
        },
    },
    {
        "id": "MP-09",
        "tipo": "borde",
        "escenario": "nombre de documento sin extension",
        "peticion": {"metodo": "GET", "ruta": "/documentos/03_horarios"},
        "esperado": {"estado": 422, "contiene": ["nombre"]},
        "cubre": ["RF-02"],
        "hallazgo": {
            "clasificacion": "expectativa",
            "decision": (
                "El contrato exige el nombre del documento con su extensión "
                ".md; se corrige lo esperado a 422 con el campo 'nombre', no "
                "el servicio."
            ),
        },
    },
]
