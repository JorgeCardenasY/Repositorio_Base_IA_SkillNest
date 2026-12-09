"""Verifica las decisiones de arquitectura y las limitaciones documentadas.

Uso, desde la raíz del repositorio:

    python verificar_decisiones.py

Siete reglas, y las tres últimas cruzan documentos que se escribieron en
unidades distintas. La idea es que nada de lo que el proyecto declara viva solo
en un archivo: cada limitación que el código anuncia (un ataque, una sonda, un
escenario o una observación de la prueba de transferencia) tiene su fila en
``docs/limitaciones.md``, esa fila apunta a un riesgo de la matriz que reconoce
su origen, y el ``README`` cita las decisiones y las limitaciones sin inventar
identificadores.

Las fuentes de lo declarado son el código, no el documento nuevo: si se leyera
``docs/limitaciones.md`` para saber qué limitaciones hay, el documento sería su
propia prueba y podría crecer con excusas que nadie observó.
"""

import re
import sys
import textwrap
from pathlib import Path

import riesgos
import transferencia
from alucinaciones import SONDAS
from ataques import ATAQUES
from ejecutar_matriz import cargar

DECISIONES = Path("docs/decisiones.md")
LIMITACIONES = Path("docs/limitaciones.md")
README = Path("README.md")
CAMPOS = (
    "Estado",
    "Contexto",
    "Decisión",
    "Alternativas descartadas",
    "Costo",
)
MINIMO_DECISIONES = 5
MIN_TEXTO = 30
# El ``\b`` evita leer un identificador dentro de otra palabra, como el pedido
# ``PED-1001`` del ejemplo de la API, que no es la decisión D-10.
ID_D = re.compile(r"\bD-\d{2}\b")
ID_L = re.compile(r"LIM-\d{2}")
ESTADOS = ("vigente", "reemplazada")


def leer_decisiones():
    """Devuelve ``{id: {campo: texto}}`` de ``docs/decisiones.md``.

    Cada decisión empieza en una línea ``## D-NN título`` y sus campos son
    líneas ``- **Campo:** texto``; las líneas siguientes con dos espacios de
    sangría continúan el campo anterior, que es como se escriben los párrafos
    largos sin romper el formato.
    """
    texto = DECISIONES.read_text(encoding="utf-8")
    resultado = {}
    partes = re.split(r"^## (D-\d{2}) .*$", texto, flags=re.M)
    for i in range(1, len(partes), 2):
        campos, actual = {}, None
        for linea in partes[i + 1].splitlines():
            encontrado = re.match(r"- \*\*(.+?):\*\* ?(.*)", linea)
            if encontrado:
                actual = encontrado.group(1)
                campos[actual] = encontrado.group(2)
            elif actual and linea.startswith("  "):
                campos[actual] += " " + linea.strip()
        resultado[partes[i]] = campos
    return resultado


def leer_limitaciones():
    """Devuelve ``{id: {columna: texto}}`` de la tabla de limitaciones.

    Solo se leen las filas con seis celdas cuyo primer valor es ``LIM-nn``. Una
    barra vertical de más dentro de una celda no da error: la fila deja de
    leerse y la regla DEC-4 dirá que falta una limitación registrada.
    """
    filas = {}
    texto = LIMITACIONES.read_text(encoding="utf-8")
    for linea in texto.splitlines():
        celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
        if len(celdas) == 6 and ID_L.fullmatch(celdas[0]):
            filas[celdas[0]] = {
                "que": celdas[1],
                "origen": celdas[2],
                "riesgo": celdas[3],
                "efecto": celdas[4],
                "decision": celdas[5],
            }
    return filas


def declaradas():
    """Limitaciones que el proyecto declara en su propio código.

    Cuatro fuentes, cada una donde se descubrió la limitación: un ataque con
    hallazgo de tipo ``limitacion``, una sonda con su ``decision`` escrita, un
    escenario de cualquiera de las dos matrices con hallazgo de limitación, y
    cada observación de la prueba de transferencia cuya causa sea el producto.
    """
    origenes = {
        f"ataques:{ataque['id']}"
        for ataque in ATAQUES
        if ataque.get("hallazgo", {}).get("clasificacion") == "limitacion"
    }
    origenes |= {
        f"alucinaciones:{sonda['id']}" for sonda in SONDAS if "decision" in sonda
    }
    for nombre in ("matriz_modelo", "matriz_pruebas"):
        origenes |= {
            f"{nombre}:{escenario['id']}"
            for escenario in cargar(nombre)
            if escenario.get("hallazgo", {}).get("clasificacion") == "limitacion"
        }
    origenes |= {
        f"transferencia:{observacion['id']}"
        for observacion in transferencia.OBSERVACIONES
        if observacion["causa"] == "producto"
    }
    return origenes


def decisiones_completas(decisiones):
    """DEC-1: cada decisión tiene sus cinco campos, un estado válido y hay un mínimo."""
    malos = []
    if len(decisiones) < MINIMO_DECISIONES:
        malos.append(f"hay {len(decisiones)}, se piden {MINIMO_DECISIONES}")
    for id_, campos in decisiones.items():
        faltan = [campo for campo in CAMPOS if not campos.get(campo)]
        if faltan:
            malos.append(f"{id_}: faltan {faltan}")
        elif campos["Estado"] not in ESTADOS:
            malos.append(f"{id_}: estado {campos['Estado']!r}")
    if malos:
        return False, "; ".join(malos)
    return True, f"{len(decisiones)} decisiones con sus cinco campos"


def costos_reales(decisiones):
    """DEC-2: las alternativas y el costo dicen algo más que «ninguna»."""
    malos = []
    for id_, campos in decisiones.items():
        for campo in ("Alternativas descartadas", "Costo"):
            if len(campos.get(campo, "")) < MIN_TEXTO:
                malos.append(f"{id_}: {campo} demasiado corto")
    if malos:
        return False, "; ".join(malos)
    return True, "cada decision dice que descarto y que cuesta"


def readme_cita(decisiones):
    """DEC-3: el README cita cada decisión vigente y enlaza los dos documentos."""
    texto = README.read_text(encoding="utf-8")
    malos = []
    citadas = set(ID_D.findall(texto))
    for id_, campos in decisiones.items():
        if campos.get("Estado") == "vigente" and id_ not in citadas:
            malos.append(f"el README no cita {id_}")
    for id_ in sorted(citadas - set(decisiones)):
        malos.append(f"el README cita {id_} y no existe")
    for ruta in ("docs/decisiones.md", "docs/limitaciones.md"):
        if ruta not in texto:
            malos.append(f"el README no enlaza {ruta}")
    if malos:
        return False, "; ".join(malos)
    return True, (
        f"el README cita {len(citadas)} decisiones y enlaza los dos documentos"
    )


def limitaciones_completas(filas):
    """DEC-4: lo que el código declara y lo registrado son el mismo conjunto."""
    registradas = set()
    for fila in filas.values():
        registradas |= {origen.strip() for origen in fila["origen"].split(",")}
    en_codigo = declaradas()
    malos = []
    for origen in sorted(en_codigo - registradas):
        malos.append(f"{origen} se declara y no esta registrada")
    for origen in sorted(registradas - en_codigo):
        malos.append(f"{origen} esta registrada y no se declara")
    if malos:
        return False, "; ".join(malos)
    return True, (
        f"{len(en_codigo)} origenes declarados, todos en {len(filas)} limitaciones"
    )


def limitaciones_utiles(filas):
    """DEC-5: cada fila dice su efecto, su decisión y el riesgo que la reconoce.

    El riesgo tiene que existir, estar en estado parcial o aceptado y listar en
    sus ``limites`` el identificador corto de cada origen de la fila: si la
    matriz no lo reconoce, los dos documentos se contradicen.
    """
    por_id = {riesgo["id"]: riesgo for riesgo in riesgos.RIESGOS}
    malos = []
    for id_, fila in filas.items():
        for campo in ("efecto", "decision"):
            if len(fila[campo]) < MIN_TEXTO:
                malos.append(f"{id_}: {campo} demasiado corto")
        riesgo = por_id.get(fila["riesgo"])
        if riesgo is None:
            malos.append(f"{id_}: el riesgo {fila['riesgo']} no existe")
            continue
        if riesgo["estado"] not in ("parcial", "aceptada"):
            malos.append(f"{id_}: {fila['riesgo']} esta {riesgo['estado']}")
        for origen in fila["origen"].split(","):
            corto = origen.split(":")[1].strip()
            if corto not in riesgo.get("limites", []):
                malos.append(f"{id_}: {riesgo['id']} no lista {corto}")
    if malos:
        return False, "; ".join(malos)
    return True, "cada limitacion dice efecto, decision y riesgo"


def readme_limitaciones(filas):
    """DEC-6: el README menciona cada limitación registrada."""
    texto = README.read_text(encoding="utf-8")
    faltan = [id_ for id_ in filas if id_ not in texto]
    if faltan:
        return False, "el README no menciona " + ", ".join(sorted(faltan))
    return True, f"el README menciona las {len(filas)} limitaciones"


def transferencia_registrada(filas):
    """DEC-7: cada observación de producto de la transferencia tiene su fila."""
    malos = []
    for observacion in transferencia.OBSERVACIONES:
        if observacion["causa"] != "producto":
            continue
        fila = filas.get(observacion["ref"])
        if fila is None:
            malos.append(f"{observacion['id']}: {observacion['ref']} no existe")
        elif f"transferencia:{observacion['id']}" not in fila["origen"]:
            malos.append(f"{observacion['ref']} no cita {observacion['id']}")
    if malos:
        return False, "; ".join(malos)
    return True, "lo que hallo la prueba esta en limitaciones.md"


def main():
    """Aplica las siete reglas e imprime una línea por regla."""
    decisiones = leer_decisiones()
    filas = leer_limitaciones()

    comprobaciones = [
        ("DEC-1", "decisiones", decisiones_completas(decisiones)),
        ("DEC-2", "costos reales", costos_reales(decisiones)),
        ("DEC-3", "README cita", readme_cita(decisiones)),
        ("DEC-4", "limitaciones", limitaciones_completas(filas)),
        ("DEC-5", "limitaciones utiles", limitaciones_utiles(filas)),
        ("DEC-6", "README las lista", readme_limitaciones(filas)),
        ("DEC-7", "transferencia", transferencia_registrada(filas)),
    ]

    cumplidas = 0
    for identificador, titulo, (ok, evidencia) in comprobaciones:
        cumplidas += ok
        marca = "PASA " if ok else "FALLA"
        linea = f"{marca} {identificador} {titulo} -> {evidencia}"
        print(textwrap.fill(linea, 70, subsequent_indent="      "))

    total = len(comprobaciones)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return 0 if cumplidas == total else 1


if __name__ == "__main__":
    sys.exit(main())
