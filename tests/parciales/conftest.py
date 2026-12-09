"""Dobles compartidos por las pruebas parciales de la cadena (U3.4-01).

``StoreFijo`` imita la única parte del índice que usa ``recuperar``: devuelve
pares ``(Document, distancia)``, como Chroma, con distancias parecidas a las
medidas sobre ``vectorstore/`` (check-in 0,42 y error 429 0,53 tienen respuesta;
traslado 0,70 no la tiene).

Con estos dobles la recuperación se prueba sin abrir el índice, sin red y sin
clave, que es lo que hace parcial a una prueba.

Ojo con el modelo: ``ejecutar`` sin ``modelo=`` usa el real. Toda prueba de esta
carpeta que recorra la cadena inyecta ``ModeloSimulado()`` o un espía; si no, la
prueba dejaría de ser parcial y gastaría cuota en cada ejecución.
"""

from langchain_core.documents import Document

CHECKIN = "Check-in a partir de las 15:00."
CHECKIN_FUENTE = "03_horarios.md"

REINTENTOS = "Ante un error 429 espera y reintenta con espera exponencial."
REINTENTOS_FUENTE = "05_cliente_reintentos.md"

CONTACTO = "El teléfono de reservas es +56 58 2 224444."
CONTACTO_FUENTE = "02_ubicacion_contacto.md"

LEJANO = "Habitaciones estandar con vistas al jardin."
LEJANO_FUENTE = "01_habitaciones.md"

# Distancias medidas sobre el índice real del hotel.
DISTANCIA_CERCANA = 0.42
DISTANCIA_MEDIA = 0.53
DISTANCIA_LEJANA = 0.99


def documento(texto, fuente):
    """Devuelve el ``Document`` que el índice guarda para un fragmento."""
    return Document(texto, metadata={"fuente": fuente})


class StoreFijo:
    """Índice doble: devuelve los pares que se le dan, cortados a ``k``."""

    def __init__(self, pares=None):
        self.pares = (
            [
                (documento(CHECKIN, CHECKIN_FUENTE), DISTANCIA_CERCANA),
                (documento(REINTENTOS, REINTENTOS_FUENTE), DISTANCIA_MEDIA),
                (documento(LEJANO, LEJANO_FUENTE), DISTANCIA_LEJANA),
            ]
            if pares is None
            else pares
        )
        self.consultas = []

    def similarity_search_with_score(self, pregunta, k=3):
        self.consultas.append((pregunta, k))
        return self.pares[:k]
