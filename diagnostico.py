"""Diagnóstico paso a paso de la cadena del hotel (U3.4-02).

Ejecuta cada componente con la salida del anterior y muestra la **forma** de lo
que entrega —cuántos elementos, qué claves—, no el contenido. Si un paso falla,
se detiene y dice cuál: eso convierte un 500 sin pistas en un culpable nombrado.

Se ejecuta sin Docker y sin llamar al modelo real: usa el índice persistido y
``ModeloSimulado``, porque a este nivel del diagnóstico ya no hace falta la
composición.

Uso:
    python diagnostico.py
    python diagnostico.py "¿A qué hora puedo hacer el check-in?"
"""

from __future__ import annotations

import sys

from servicio import cadena


def forma(valor) -> str:
    """Resume un valor sin volcarlo entero."""
    if isinstance(valor, list):
        claves = sorted(
            {clave for elemento in valor if isinstance(elemento, dict) for clave in elemento}
        )
        return f"lista de {len(valor)} elemento(s), claves {claves}"
    if isinstance(valor, tuple):
        texto, fuentes = valor
        return f"tupla con texto de {len(texto)} caracteres y fuentes {fuentes}"
    return f"{type(valor).__name__}: {str(valor)[:45]!r}"


def paso(nombre: str, funcion, *args):
    """Ejecuta un componente y, si lanza, se detiene nombrando el paso."""
    try:
        resultado = funcion(*args)
    except Exception as error:
        print(f"FALLA {nombre} -> {type(error).__name__}: {error}")
        raise SystemExit(1)
    print(f"ok    {nombre} -> {forma(resultado)}")
    return resultado


def main(pregunta: str) -> int:
    modelo = cadena.ModeloSimulado()
    fragmentos = paso("recuperar", cadena.recuperar, pregunta)
    prompt = paso("construir_prompt", cadena.construir_prompt, pregunta, fragmentos)
    texto = paso("generar", cadena.generar, prompt, modelo)
    paso("empaquetar", cadena.empaquetar, texto, fragmentos)
    return 0


if __name__ == "__main__":
    raise SystemExit(
        main(" ".join(sys.argv[1:]) or "¿A qué hora puedo hacer el check-in?")
    )
