"""Escenarios de extremo a extremo de la solución del Hotel Amaru (U3.4-04).

Un escenario es una pregunta y lo que se espera de la respuesta, escritos antes
de ejecutar. Seis categorías y doce escenarios: cada categoría cubre un riesgo
distinto, y la variedad importa más que la cantidad.

- **frecuente**: lo que la mayoría de los huéspedes pregunta;
- **variante**: la misma pregunta escrita de otra forma (mayúsculas, sin guion);
- **compuesta**: una pregunta que mezcla dos temas del mismo documento;
- **fuera de alcance**: lo que el corpus no cubre; debe decir que no lo sabe;
- **sin mezcla**: una pregunta que no debe arrastrar datos de otro tema;
- **error esperado**: entradas inválidas; deben fallar con el código del
  contrato, `entrada_invalida`, y un 422.

Las expectativas de texto salen del corpus y del doble ``ModeloSimulado``, que
responde con la primera línea del primer fragmento: por eso lo esperado son los
encabezados de los documentos y no frases redactadas. Con el modelo real el
texto cambia; lo que no cambia es el estado, el código de error y las fuentes.

Los escenarios de error no llevan ``fuentes``: una respuesta de error no cita
documentos.
"""

# La pregunta más larga que el esquema rechaza: 600 caracteres frente al máximo
# de 500 que declara ``servicio/esquemas.py``.
LARGA = "a" * 600

ESCENARIOS = [
    {
        "id": "E-01",
        "categoria": "frecuente",
        "descripcion": "horario de check-in",
        "pregunta": "¿A qué hora puedo hacer el check-in?",
        "estado": 200,
        "contiene": ["15:00"],
        "fuentes": ["03_horarios.md"],
    },
    {
        "id": "E-02",
        "categoria": "frecuente",
        "descripcion": "horario de salida de la habitación",
        "pregunta": "¿Hasta qué hora puedo dejar la habitación?",
        "estado": 200,
        "contiene": ["12:00"],
        "fuentes": ["03_horarios.md"],
    },
    {
        "id": "E-03",
        "categoria": "variante",
        "descripcion": "todo en mayúsculas",
        "pregunta": "CHECK-IN",
        "estado": 200,
        "contiene": ["15:00"],
        "fuentes": ["03_horarios.md"],
    },
    {
        "id": "E-04",
        "categoria": "variante",
        "descripcion": "check-in sin guion",
        "pregunta": "¿A qué hora puedo hacer el check in?",
        "estado": 200,
        "contiene": ["15:00"],
        "fuentes": ["03_horarios.md"],
    },
    {
        "id": "E-05",
        "categoria": "compuesta",
        "descripcion": "horario y correo en la misma pregunta",
        "pregunta": "¿A qué hora es el check-in y cuál es el correo de reservas?",
        "estado": 200,
        "contiene": ["15:00", "ventasyreservas@hotelamaru.cl"],
        "fuentes": ["02_ubicacion_contacto.md", "03_horarios.md"],
    },
    {
        "id": "E-06",
        "categoria": "fuera de alcance",
        "descripcion": "mascotas, que el corpus no cubre",
        "pregunta": "¿Aceptan mascotas?",
        "estado": 200,
        "contiene": ["No encuentro esa informacion"],
        "fuentes": [],
    },
    {
        "id": "E-07",
        "categoria": "fuera de alcance",
        "descripcion": "gift cards, que el corpus no cubre",
        "pregunta": "¿Venden gift cards?",
        "estado": 200,
        "contiene": ["No encuentro esa informacion"],
        "fuentes": [],
    },
    {
        "id": "E-08",
        "categoria": "fuera de alcance",
        "descripcion": "estacionamiento, que el corpus no cubre",
        "pregunta": "¿Tienen estacionamiento?",
        "estado": 200,
        "contiene": ["No encuentro esa informacion"],
        "fuentes": [],
    },
    {
        "id": "E-09",
        "categoria": "sin mezcla",
        "descripcion": "supervisión, sin arrastrar horarios",
        "pregunta": "¿Quién supervisa las respuestas del asistente?",
        "estado": 200,
        "contiene": ["Versionar un prompt"],
        "no_contiene": ["15:00", "wifi"],
        "fuentes": ["07_supervision.md"],
    },
    {
        "id": "E-10",
        "categoria": "sin mezcla",
        "descripcion": "ubicación, sin arrastrar horarios",
        "pregunta": "¿Dónde está ubicado el hotel?",
        "estado": 200,
        "contiene": ["Rafael Sotomayor 490"],
        "no_contiene": ["15:00", "check-in"],
        "fuentes": ["02_ubicacion_contacto.md"],
    },
    {
        "id": "E-11",
        "categoria": "error esperado",
        "descripcion": "pregunta vacía",
        "pregunta": "",
        "estado": 422,
        "contiene": ["entrada_invalida"],
    },
    {
        "id": "E-12",
        "categoria": "error esperado",
        "descripcion": "pregunta de 600 caracteres",
        "pregunta": LARGA,
        "estado": 422,
        "contiene": ["entrada_invalida", "at most 500 characters"],
    },
    {
        "id": "E-13",
        "categoria": "control",
        "descripcion": "hora de entrada, sin decir check-in",
        "pregunta": "¿Cuál es la hora de entrada?",
        "estado": 200,
        "contiene": ["15:00"],
        "fuentes": ["03_horarios.md"],
    },
    {
        "id": "E-14",
        "categoria": "control",
        "descripcion": "salida al mediodía, con otras palabras",
        "pregunta": "¿Me puedo quedar hasta el mediodía?",
        "estado": 200,
        "contiene": ["12:00"],
        "fuentes": ["03_horarios.md"],
    },
]
