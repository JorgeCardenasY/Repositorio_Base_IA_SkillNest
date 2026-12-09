"""Verifica el registro de la prueba de transferencia.

Uso, desde la raíz del repositorio:

    python verificar_transferencia.py

Seis reglas, una línea por regla, y código 0 solo si se cumplen las seis. Las dos
últimas miran el proyecto: que cada arreglo anotado aparezca de verdad donde se
dijo, y que el registro no esté viejo.

Desviaciones conscientes respecto de la lección 25342, todas por este proyecto:

- ``preguntas_al_autor`` cuenta las veces que el lector tuvo que salir de los
  documentos, porque la prueba de esta entrega no tuvo un autor a quien
  preguntar; así TRA-3 sigue midiendo algo real.
- La huella cubre el lector, las pasadas y las observaciones, no el método: una
  nota de cómo se hizo la prueba no debe invalidar los datos.
"""

import re
import sys
import textwrap
from pathlib import Path

import registrar_transferencia as reg
import transferencia as t

CAMPOS = ("id", "pasada", "momento", "que_paso", "pregunto", "causa", "arreglo", "estado")
HUELLA = re.compile(r"Huella del registro: ([0-9a-f]{12})")


def estructura():
    """TRA-1: cada observación tiene sus campos, su causa y su estado."""
    problemas, vistos = [], set()
    for observacion in t.OBSERVACIONES:
        falta = [campo for campo in CAMPOS if campo not in observacion]
        if falta:
            problemas.append(f"{observacion.get('id', '?')}: faltan {falta}")
            continue
        if observacion["id"] in vistos:
            problemas.append(f"{observacion['id']} repetido")
        vistos.add(observacion["id"])
        if observacion["causa"] not in t.CAUSAS:
            problemas.append(f"{observacion['id']}: causa {observacion['causa']!r}")
        if observacion["estado"] not in t.ESTADOS:
            problemas.append(f"{observacion['id']}: estado {observacion['estado']!r}")
    if not t.OBSERVACIONES:
        problemas.append("no hay observaciones")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(t.OBSERVACIONES)} observaciones completas"


def meta_cumplida():
    """TRA-2: la última pasada llegó, en tiempo y sin salir de los documentos."""
    ultima = t.PASADAS[-1]
    if reg.cumple(ultima):
        return True, (
            f"la pasada {ultima['numero']} llego en {ultima['minutos']} min y sin "
            "preguntas"
        )
    return False, (
        f"la ultima pasada tardo {ultima['minutos']} min con "
        f"{ultima['preguntas_al_autor']} preguntas"
    )


def preguntas_coherentes():
    """TRA-3: las preguntas de cada pasada son las observaciones que las cuentan."""
    malos = []
    for pasada in t.PASADAS:
        contadas = sum(
            observacion["pregunto"]
            for observacion in t.OBSERVACIONES
            if observacion["pasada"] == pasada["numero"]
        )
        if contadas != pasada["preguntas_al_autor"]:
            malos.append(
                f"pasada {pasada['numero']}: dice "
                f"{pasada['preguntas_al_autor']} y las observaciones suman {contadas}"
            )
    if malos:
        return False, "; ".join(malos)
    return True, "las preguntas de cada pasada coinciden"


def arreglos_aplicados():
    """TRA-4: la frase de cada verificación existe en el archivo que se dijo."""
    malos, vistos = [], 0
    for observacion in t.OBSERVACIONES:
        if observacion["causa"] == "producto":
            continue
        archivo, clave = observacion.get("verificacion", (None, None))
        if not archivo:
            malos.append(f"{observacion['id']}: sin verificacion")
            continue
        vistos += 1
        ruta = Path(archivo)
        if not ruta.is_file():
            malos.append(f"{observacion['id']}: no existe {archivo}")
        elif clave not in ruta.read_text(encoding="utf-8"):
            malos.append(f"{observacion['id']}: {archivo} no dice {clave!r}")
    if malos:
        return False, "; ".join(malos)
    return True, f"{vistos} arreglos aparecen donde se dijo"


def productos_declarados():
    """TRA-5: lo que es del producto apunta a una limitación y queda declarado."""
    malos = []
    for observacion in t.OBSERVACIONES:
        if observacion["causa"] != "producto":
            continue
        if not re.fullmatch(r"LIM-\d{2}", observacion.get("ref", "")):
            malos.append(f"{observacion['id']}: sin limitacion LIM-xx")
        if observacion["estado"] != "declarada":
            malos.append(f"{observacion['id']}: debe quedar declarada")
    if malos:
        return False, "; ".join(malos)
    return True, "lo que es del producto se declara como limitacion"


def registro_vigente():
    """TRA-6: el registro escrito trae la huella de los datos de ahora."""
    try:
        texto = reg.REGISTRO.read_text(encoding="utf-8")
    except OSError:
        return False, f"no existe {reg.REGISTRO}"
    encontrada = HUELLA.search(texto)
    if not encontrada:
        return False, "el registro no trae huella"
    actual = reg.huella()
    if encontrada.group(1) != actual:
        return False, f"huella {encontrada.group(1)}, el registro es {actual}"
    return True, f"registro {encontrada.group(1)}"


def main():
    comprobaciones = [
        ("TRA-1", "estructura", estructura()),
        ("TRA-2", "meta cumplida", meta_cumplida()),
        ("TRA-3", "preguntas", preguntas_coherentes()),
        ("TRA-4", "arreglos aplicados", arreglos_aplicados()),
        ("TRA-5", "producto declarado", productos_declarados()),
        ("TRA-6", "registro vigente", registro_vigente()),
    ]
    cumplidas = 0
    for identificador, nombre, (bien, evidencia) in comprobaciones:
        cumplidas += bien
        marca = "PASA " if bien else "FALLA"
        linea = f"{marca} {identificador} {nombre} -> {evidencia}"
        print(textwrap.fill(linea, 70, subsequent_indent="      "))
    total = len(comprobaciones)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return 0 if cumplidas == total else 1


if __name__ == "__main__":
    sys.exit(main())
