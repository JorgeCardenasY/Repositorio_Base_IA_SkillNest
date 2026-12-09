"""Elección del modelo y su componente de respaldo (U3.4-08).

En esta solución el cliente real de Gemini está integrado y probado desde el
Módulo 2, así que la pieza incompleta no es el cliente sino su **disponibilidad**:
sin clave, con la cuota agotada o con el proveedor caído, el modelo real no
puede responder. Ese es el caso que cubre el respaldo.

Las cinco reglas se cumplen aquí:

1. **Mismo contrato**: ``ModeloRespaldo`` hereda de ``ModeloSimulado``, así que
   ``generar(prompt)`` devuelve un texto y las mismas pruebas de contrato valen
   para los dos;
2. **Se activa a propósito**: hace falta ``PERMITIR_RESPALDO=1``; sin permiso y
   sin modelo real disponible, la API responde 503 a la vista;
3. **Se ve**: ``/salud`` publica ``modelo_activo`` con el nombre del que atiende;
4. **Es temporal**: la condición de retiro está escrita en ``docs/respaldos.md``;
5. **Se declara**: ``registrar_ejecucion.py`` le pregunta a la API qué modelo
   atiende y lo anota en el registro, en lugar de suponerlo.
"""

from servicio import config

# La excepción nace en la cadena, que también la necesita cuando falta la clave
# para los embeddings; se reexporta aquí para no romper a quien la importa de
# este módulo desde U3.4-08.
from servicio.cadena import ModeloNoDisponible, ModeloSimulado  # noqa: F401


class ModeloReal:
    """La pieza real: el chat de Gemini de ``registro_rag``.

    El cliente está integrado; lo que puede faltar es la clave o la cuota del
    proveedor. ``motivo_no_disponible`` lo dice sin revelar la clave.
    """

    nombre = "real"

    @staticmethod
    def motivo_no_disponible():
        """Devuelve por qué no se puede usar, o ``None`` si se puede."""
        if not config.modelo_configurado():
            return "falta GEMINI_API_KEY"
        if config.modelo_caido():
            return "el proveedor de modelos no responde"
        return None

    def __init__(self, chat=None):
        self._chat = chat

    @property
    def chat(self):
        """El chat real se construye la primera vez que se usa, no al elegir."""
        if self._chat is None:
            from registro_rag import modelo_de_chat

            self._chat = modelo_de_chat()
        return self._chat

    def generar(self, prompt: str) -> str:
        motivo = self.motivo_no_disponible()
        if motivo:
            raise ModeloNoDisponible(motivo)
        return getattr(self.chat.invoke(prompt), "content", "")


class ModeloRespaldo(ModeloSimulado):
    """Reemplaza a la pieza real mientras no está disponible.

    Cambia solo el nombre: el comportamiento es el del doble, porque el contrato
    es el mismo y así sustituirlo no rompe al componente siguiente.
    """

    nombre = "respaldo"


def elegir_modelo():
    """Devuelve el modelo que atiende ahora, o falla a la vista.

    - sin pedir el real, atiende el simulado;
    - si se pide el real y está disponible, atiende el real;
    - si se pide el real y no está, solo entra el respaldo con permiso explícito;
    - en cualquier otro caso lanza ``ModeloNoDisponible`` con el motivo.

    No hay ningún camino por el que el respaldo se active sin que alguien lo
    haya permitido.
    """
    if config.modelo_pedido() != "real":
        return ModeloSimulado()

    motivo = ModeloReal.motivo_no_disponible()
    if motivo is None:
        return ModeloReal()

    if config.respaldo_permitido():
        return ModeloRespaldo()

    raise ModeloNoDisponible(motivo)
