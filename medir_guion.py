"""Ritmo de exposición y cronometraje del guion de la defensa (U3.7-02).

Un guion de ocho minutos no se mide a ojo: se cuenta lo que se va a decir y se
compara con el tiempo del que se dispone. Este módulo tiene una sola cifra
—cuántas palabras por minuto se hablan— y las dos operaciones que la usan: las
palabras de un texto y los segundos que tardan en decirse.

La cifra es una **estimación declarada**, no una medición: 130 palabras por
minuto es un ritmo de exposición tranquilo en español. Si en el ensayo real se
habla más rápido o más lento, se corrige aquí y todo lo que mide cambia a la
vez, que es el motivo de que viva en un solo sitio.

Uso:
    python -c "import medir_guion; print(medir_guion.segundos_hablados('texto'))"
"""

PALABRAS_POR_MINUTO = 130


def palabras(texto: str) -> int:
    """Cuenta las palabras de un texto, sin contar espacios en blanco de más."""
    return len((texto or "").split())


def segundos_hablados(texto: str) -> float:
    """Devuelve los segundos que se tarda en decir ``texto`` a este ritmo."""
    return palabras(texto) * 60 / PALABRAS_POR_MINUTO


def formatear(segundos: float) -> str:
    """Formatea una duración: ``"0,8 s"``, ``"47 s"`` o ``"1 min 05 s"``."""
    if segundos < 10:
        return f"{segundos:.1f} s".replace(".", ",")
    total = int(round(segundos))
    minutos, resto = divmod(total, 60)
    if not minutos:
        return f"{resto} s"
    return f"{minutos} min {resto:02d} s"


if __name__ == "__main__":
    print(f"Ritmo: {PALABRAS_POR_MINUTO} palabras por minuto")
    print(f"Una palabra tarda {segundos_hablados('una'):.2f} s")
    print(f"1 minuto de habla son unas {PALABRAS_POR_MINUTO} palabras")
