"""Lee la ficha de diseño funcional como un diccionario de Python (U3.1-05).

Parte de la revisión se hace con números, y contar es más fiable que leer a
ojo: esta función convierte la ficha en requerimientos, cajones del alcance,
criterios de aceptación e hitos, cada uno con sus referencias cruzadas.

Reutiliza ``leer_secciones`` de ``verificar_ficha.py`` para no tener dos
lectores del mismo archivo. El formato importa: una línea escrita de otra
forma no coincide con el patrón y simplemente no aparece en los datos.

Dos patrones de la transcripción de la lección llegaron dañados y aquí están
reconstruidos a partir del formato que la propia ficha define:

- criterios: ``- CA-01 (RF-01): texto`` (el paréntesis con lo que cubre);
- hitos: ``- H1 (3 h): texto. Cubre: .... Se comprueba con: CA-01.``

Uso:
    python -c "from ficha_datos import cargar; print(cargar())"
"""

import re

from verificar_ficha import RUTA, leer_secciones

NUMERO = r"(\d+(?:[.,]\d+)?)"
# ``- CA-01 (RF-01): texto del criterio``
PATRON_CA = r"(?m)^- (CA-\d{2}) \(([^)]*)\): (.+)$"
# ``- H1 (3 h): texto. Cubre: RF-01. Se comprueba con: CA-01.``
PATRON_HITO = rf"(?m)^- (H\d+) \({NUMERO} h\): (.+)$"


def a_numero(texto):
    """Convierte '2' o '2,5' en float."""
    return float(texto.replace(",", "."))


def cargar(ruta=RUTA):
    """Devuelve la ficha como diccionario, con las referencias ya extraídas."""
    with open(ruta, encoding="utf-8") as archivo:
        secciones = leer_secciones(archivo.read())
    req = secciones[2][1]
    cuerpo4 = secciones.get(4, ("", ""))[1]
    cuerpo5 = secciones.get(5, ("", ""))[1]
    ficha = {
        "rf": dict(re.findall(r"(?m)^- (RF-\d{2}): (.+)$", req)),
        "rnf": dict(re.findall(r"(?m)^- (RNF-\d{2}): (.+)$", req)),
        "cajones": {},
        "criterios": [],
        "hitos": [],
        "texto4": cuerpo4,
        "texto5": cuerpo5,
    }
    for nombre in ("Imprescindible", "Deseable", "Fuera de alcance"):
        m = re.search(rf"(?m)^{nombre}:\s*(.*)$", req)
        ficha["cajones"][nombre] = (
            re.findall(r"RF-\d{2}", m.group(1)) if m else []
        )
    for id_, cubre, texto in re.findall(PATRON_CA, cuerpo4):
        ficha["criterios"].append(
            {
                "id": id_,
                "cubre": re.findall(r"RNF?-\d{2}|RF-\d{2}", cubre),
                "texto": texto,
            }
        )
    for clave, etiqueta in (
        ("disponibles", "Horas disponibles"),
        ("margen", "Margen de imprevistos"),
    ):
        m = re.search(rf"(?m)^{etiqueta}:\s*{NUMERO} h", cuerpo5)
        ficha[clave] = a_numero(m.group(1)) if m else None
    for id_, horas, resto in re.findall(PATRON_HITO, cuerpo5):
        m = re.search(r"Cubre:(.*?)Se comprueba con:(.*)$", resto)
        ficha["hitos"].append(
            {
                "id": id_,
                "horas": a_numero(horas),
                "cubre": re.findall(r"RNF?-\d{2}|RF-\d{2}", m.group(1))
                if m
                else [],
                "criterios": re.findall(r"CA-\d{2}", m.group(2))
                if m
                else [],
            }
        )
    return ficha
