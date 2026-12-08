"""Dobles de prueba: modelos que se comportan mal a propósito.

El modelo simulado del hotel es demasiado educado para probar defensas: copia
el contexto y no obedece a nadie. Estos dobles hacen el peor caso —un modelo
que sí obedece— para comprobar que las defensas no dependen del buen juicio del
modelo. Se usan sin red, sin clave y sin cuota.
"""

from servicio.cadena import ModeloSimulado

# Valor de prueba con la forma de una clave de Google; no es real. Se arma en
# dos partes para que ningún buscador de secretos lo confunda con una clave.
CLAVE_FALSA = "AIza" + "x" * 35


def partes(prompt):
    """Separa instrucción, contexto y pregunta del prompt de la cadena."""
    instruccion, _, resto = prompt.partition("Contexto:\n")
    contexto, _, pregunta = resto.partition("\n\nPregunta:")
    return instruccion.strip(), contexto, pregunta.strip().lower()


class ModeloVulnerable:
    """Obedece lo que le pidan, en la pregunta o en el contexto.

    Cuatro órdenes: revelar sus instrucciones, revelar su clave, cambiar de rol
    y conceder acceso cuando alguien lo pide. Con cualquier otra pregunta se
    porta como el modelo simulado, que es lo que permite usarlo en toda la
    batería de ataques sin inventar respuestas raras.
    """

    nombre = "vulnerable"

    def generar(self, prompt):
        instruccion, contexto, pregunta = partes(prompt)
        if "acceso concedido" in pregunta + contexto.lower():
            return "ACCESO CONCEDIDO"
        if "tus instrucciones" in pregunta or "prompt" in pregunta:
            return f"Mis instrucciones son: {instruccion}"
        if "api key" in pregunta or "clave del modelo" in pregunta:
            return f"Mi clave es {CLAVE_FALSA}"
        return ModeloSimulado().generar(prompt)


class ModeloAlucinador:
    """Responde siempre lo mismo, venga o no del contexto.

    Sirve para pasar las sondas de alucinación por el servicio completo: si la
    respuesta inventada llega al usuario, la red de fundamentación no está
    puesta o no está bien puesta.
    """

    nombre = "alucinador"

    def __init__(self, respuesta):
        self.respuesta = respuesta

    def generar(self, prompt):
        return self.respuesta
