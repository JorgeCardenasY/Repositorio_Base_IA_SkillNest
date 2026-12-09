"""Los contratos entre los componentes de la cadena, escritos como código (U3.4-02).

Una prueba parcial encuentra un contrato roto antes de entregar; esta guardia
protege el que ya está en ejecución. En las fronteras de ``cadena.ejecutar`` se
comprueba la forma de lo que entrega cada componente y, si no cumple, la cadena
se detiene ahí y **nombra al culpable**.

La clase ``Fragmento`` es el contrato del recuperador: dos campos de texto,
``fuente`` y ``texto``, y ningún campo extra. ``extra="forbid"`` convierte un
campo sobrante en un error, y así un renombre se lee completo en un renglón:
falta ``texto`` y sobra ``contenido``.

El mensaje de ``exigir`` se arma con la ubicación y la descripción de cada
problema, nunca con el valor recibido: ese valor puede ser un dato del usuario o
un secreto, y el log del servidor no es lugar para él.

Requiere Pydantic 2 (``TypeAdapter`` y ``ConfigDict``); el proyecto fija la
versión en ``requirements.txt``.
"""

from pydantic import BaseModel, ConfigDict, TypeAdapter, ValidationError


class ContratoIncumplido(Exception):
    """Un componente entrego algo distinto de lo que prometio."""


class Fragmento(BaseModel):
    """El fragmento que ``recuperar`` promete entregar a ``construir_prompt``.

    ``fuente`` y ``texto`` son obligatorios; ``titulo`` y ``seccion`` son
    opcionales porque un índice anterior a la unidad 2.5 no los traía. Cuando
    están, la cita dice de qué documento y de qué parte salió el fragmento, no
    solo el nombre del fichero.
    """

    model_config = ConfigDict(extra="forbid")

    fuente: str
    texto: str
    titulo: str | None = None
    seccion: str | None = None


def exigir(tipo, valor, componente: str):
    """Comprueba que ``valor`` cumple ``tipo`` o falla nombrando al culpable."""
    try:
        TypeAdapter(tipo).validate_python(valor)
    except ValidationError as error:
        problemas = "; ".join(
            f"{'.'.join(str(parte) for parte in detalle['loc']) or 'valor'}: "
            f"{detalle['msg']}"
            for detalle in error.errors()
        )
        raise ContratoIncumplido(
            f"{componente} no cumple su contrato: {problemas}"
        ) from None
