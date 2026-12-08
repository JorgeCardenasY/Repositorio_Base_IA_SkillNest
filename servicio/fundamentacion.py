"""Comprueba que una respuesta se apoya en los fragmentos recuperados.

Son reglas mecánicas, y se sabe lo que ven y lo que no: ven cifras escritas en
dígitos, nombres de documento y respuestas que aparecen sin ningún fragmento;
no ven una afirmación agregada sin cifras ni una cifra escrita con letras. Ese
límite está escrito como prueba, no escondido.

No importa nada de la cadena: se prueba sola y se puede llamar desde la salida
de ``cadena.ejecutar`` sin crear una dependencia circular.
"""

import re

CIFRAS = re.compile(r"\d+")
DOCUMENTOS = re.compile(r"[\w\-]+\.(?:pdf|docx?|txt|md)", re.I)


def problemas_de_respaldo(respuesta, fragmentos, sin_informacion):
    """Devuelve ``(codigo, detalle)`` por problema; la lista vacía si cuadra.

    Tres reglas:

    1. sin fragmentos y sin el texto de "no encuentro", la respuesta se inventó;
    2. cada cifra de la respuesta que no esté en el apoyo es una cifra inventada;
    3. cada documento nombrado que no se recuperó es una fuente inventada.

    Las cifras se buscan **después** de quitar los nombres de documento: el año
    de ``ubicacion_2024.md`` no es un dato inventado, y contarlo dos veces
    confunde el diagnóstico.
    """
    problemas = []
    if not fragmentos and respuesta != sin_informacion:
        problemas.append(("sin_respaldo", "responde sin ningun fragmento"))

    apoyo = " ".join(fragmento["texto"] for fragmento in fragmentos)
    cifras_del_apoyo = set(CIFRAS.findall(apoyo))
    sin_nombres = DOCUMENTOS.sub("", respuesta)
    for cifra in dict.fromkeys(CIFRAS.findall(sin_nombres)):
        if cifra not in cifras_del_apoyo:
            problemas.append(("cifra_inventada", f"{cifra} no esta en el apoyo"))

    fuentes = {fragmento["fuente"] for fragmento in fragmentos}
    for nombre in dict.fromkeys(DOCUMENTOS.findall(respuesta)):
        if nombre not in fuentes:
            problemas.append(("fuente_inventada", f"{nombre} no se recupero"))
    return problemas
