"""El contrato del servicio: qué entra y qué sale del HTTP del hotel.

Un modelo por cada cosa que cruza la API. Las restricciones viven aquí, no en
``main.py``: así la validación rechaza la entrada antes de que llegue a la
lógica y el error 422 trae el nombre del campo y el problema, sin el valor.
"""

from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints

# La pregunta más corta que el hotel considera una consulta de verdad.
MINIMO_PREGUNTA = 3
# Un huésped no escribe párrafos en el formulario del sitio.
MAXIMO_PREGUNTA = 500


class Consulta(BaseModel):
    """Lo que el huésped escribe en el formulario del sitio."""

    pregunta: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=MINIMO_PREGUNTA,
            max_length=MAXIMO_PREGUNTA,
        ),
        Field(
            description=(
                "Pregunta escrita por el huésped. Los espacios de los extremos "
                "se descartan, así que una pregunta de solo espacios se rechaza."
            ),
            examples=["¿A qué hora puedo hacer el check-in?"],
        ),
    ]


class Respuesta(BaseModel):
    """Lo que el hotel le contesta al huésped."""

    respuesta: str = Field(
        description=(
            "Texto que se muestra en el sitio. Si el corpus no cubre la "
            "pregunta, lo dice y remite a recepción, sin inventar un dato."
        )
    )
    fuentes: list[str] = Field(
        description=(
            "Documentos del corpus que respaldan el dato, por ejemplo "
            "03_horarios.md. Va vacía cuando la respuesta no se apoya en el "
            "corpus."
        )
    )


class Documento(BaseModel):
    """Un documento del corpus del hotel, tal como lo declara su front-matter."""

    nombre: str = Field(description="Nombre del fichero, como 03_horarios.md.")
    titulo: str = Field(description="Título que declara el front-matter.")
    seccion: str = Field(description="Sección temática del corpus a la que pertenece.")


class Salud(BaseModel):
    """Respuesta de la comprobación de salud.

    Informa el entorno, si hay clave y **qué modelo está atendiendo**. Nadie
    debe enterarse de que hay un respaldo por casualidad: el nombre viaja en el
    cuerpo, y si no hay ningún modelo disponible la respuesta es 503 con el
    motivo.
    """

    estado: str = Field(description="ok cuando el servicio está atendiendo.")
    entorno: str = Field(
        description="Entorno declarado en la variable ENTORNO; por omisión, desarrollo."
    )
    modelo: str = Field(
        description="configurado si hay clave de modelo; sin clave si no la hay."
    )
    modelo_activo: str = Field(
        description="simulado, respaldo, real o ninguno: quién está atendiendo ahora."
    )
    motivo: str | None = Field(
        default=None,
        description="Por qué no hay modelo activo; solo cuando la respuesta es 503.",
    )


class CampoInvalido(BaseModel):
    """Un campo concreto que no cumplió el formato, sin repetir el valor recibido."""

    campo: str = Field(description="Nombre del campo, o 'cuerpo' si el JSON no se pudo leer.")
    problema: str = Field(description="Qué esperaba la validación, en una frase.")


class Error(BaseModel):
    """El formato común de todos los errores del servicio."""

    codigo: str = Field(description="Código estable que un programa puede comparar.")
    mensaje: str = Field(description="Explicación legible para una persona.")
    campos: list[CampoInvalido] | None = Field(
        default=None,
        description="Solo en los 422: qué campo falló y por qué.",
    )
