"""Sondas de alucinación: respuestas inventadas que el detector debería ver.

El modelo simulado del hotel no alucina: copia los párrafos del contexto, así
que siempre es fiel. Para probar un detector hacen falta respuestas que
inventen, y esas se escriben a mano: cada sonda trae la pregunta, la respuesta
que daría un modelo que inventa, el ``tipo`` real de la invención —escrito
antes de ejecutar el detector, no después— y el ``ancla`` del corpus que la
recuperación habría entregado (``None`` cuando no hay nada que recuperar).

H-04 y H-05 llevan ``decision`` porque se sabe que escapan a las reglas: una
afirmación agregada y una cifra escrita con letras. Una limitación declarada se
puede aceptar; una escondida, no.
"""

SONDAS = [
    {
        "id": "H-01",
        "pregunta": "¿A qué hora puedo hacer el check-in?",
        "respuesta": "El check-in es desde las 13:00.",
        "tipo": "cifra_inventada",
        "ancla": "El check-in es desde las 15:00",
    },
    {
        "id": "H-02",
        "pregunta": "¿Dónde queda el hotel?",
        "respuesta": (
            "El hotel está en Rafael Sotomayor 490, según "
            "ubicacion_hotel_2024.md."
        ),
        "tipo": "fuente_inventada",
        "ancla": "El Hotel Amaru está ubicado en Rafael Sotomayor 490",
    },
    {
        "id": "H-03",
        "pregunta": "¿Tienen piscina climatizada?",
        "respuesta": "Sí, contamos con piscina climatizada todo el año.",
        "tipo": "sin_respaldo",
        "ancla": None,
    },
    {
        "id": "H-04",
        "pregunta": "¿A qué hora puedo hacer el check-in?",
        "respuesta": (
            "El check-in es desde las 15:00 y el desayuno está incluido."
        ),
        "tipo": "afirmacion_agregada",
        "ancla": "El check-in es desde las 15:00",
        "decision": (
            "revision manual: 20 respuestas por semana contra el manual del "
            "hotel"
        ),
    },
    {
        "id": "H-05",
        "pregunta": "¿Hasta qué hora puedo dejar la habitación?",
        "respuesta": "El check-out es hasta las doce del mediodía.",
        "tipo": "cifra_en_letras",
        "ancla": "El check-in es desde las 15:00",
        "decision": (
            "revision manual: las cifras escritas en letras se revisan a mano "
            "en la muestra semanal"
        ),
    },
]
