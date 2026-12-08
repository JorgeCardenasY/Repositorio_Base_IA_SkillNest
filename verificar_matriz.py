"""Verifica la forma de la Matriz de Pruebas y la vigencia de su registro.

Uso, desde la raíz del repositorio:

    python verificar_matriz.py [--matriz matriz_pruebas]

Seis comprobaciones, de la forma a la evidencia:

- **MAT-1** estructura: campos, identificadores únicos, al menos cuatro
  escenarios y los tres tipos;
- **MAT-2** esperado claro: cada esperado dice algo más que el estado;
- **MAT-3** trazabilidad: cada código cubierto existe en la ficha y cada
  requisito imprescindible tiene al menos un escenario;
- **MAT-4** registro vigente: la huella del registro es la de la matriz actual;
- **MAT-5** fallas clasificadas: una falla solo se acepta como limitación con
  una decisión escrita;
- **MAT-6** sin errores 5xx: un error interno no es un comportamiento que se
  pueda declarar.

El verificador comprueba la forma, no la calidad: no sabe si los bordes elegidos
son los que importan. Para eso está la tabla de técnicas de la actividad.
"""

import re
import sys
import textwrap

from ejecutar_matriz import (
    CLASIFICACIONES,
    abrir_cliente,
    cargar,
    ejecutar,
    huella,
    registro_de,
    valor,
)

TIPOS = {"valido", "invalido", "borde"}
MINIMO = 4
CAMPOS = ("id", "tipo", "escenario", "peticion", "esperado", "cubre")
FICHA = "docs/ficha_diseno_funcional.md"
CODIGO = re.compile(r"\b(?:RF|RNF|CA)-\d{2}\b")
IMPRESCINDIBLE = re.compile(r"^Imprescindible: (.*)$", re.M)
HUELLA = re.compile(r"Huella de la matriz: ([0-9a-f]{12})")
MIN_DECISION = 20


def estructura(matriz):
    """MAT-1: campos, ids únicos, mínimo de escenarios y los tres tipos."""
    problemas, vistos = [], set()
    for escenario in matriz:
        falta = [campo for campo in CAMPOS if campo not in escenario]
        if falta:
            problemas.append(f"{escenario.get('id', '?')}: faltan {falta}")
            continue
        if escenario["id"] in vistos:
            problemas.append(f"{escenario['id']}: id repetido")
        vistos.add(escenario["id"])
        if escenario["tipo"] not in TIPOS:
            problemas.append(f"{escenario['id']}: tipo {escenario['tipo']!r}")
    if len(matriz) < MINIMO:
        problemas.append(f"hay {len(matriz)}, se piden {MINIMO}")
    tipos = {escenario["tipo"] for escenario in matriz if "tipo" in escenario}
    if not TIPOS <= tipos:
        problemas.append(f"faltan tipos {sorted(TIPOS - tipos)}")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(matriz)} escenarios, los tres tipos"


def esperado_verificable(matriz):
    """MAT-2: ningún esperado se queda en el estado."""
    malos = []
    for escenario in matriz:
        esperado = escenario["esperado"]
        if "estado" not in esperado:
            malos.append(f"{escenario['id']}: sin estado")
        elif not (esperado.get("contiene") or "fuentes" in esperado):
            malos.append(f"{escenario['id']}: solo comprueba el estado")
    if malos:
        return False, "; ".join(malos)
    return True, "estado y contenido en cada esperado"


def trazabilidad(matriz):
    """MAT-3: lo que cubre cada escenario existe, y lo imprescindible no sobra."""
    try:
        ficha = open(FICHA, encoding="utf-8").read()
    except OSError:
        return False, f"no existe {FICHA}"
    declarado = IMPRESCINDIBLE.search(ficha)
    if not declarado:
        return False, f"{FICHA} no declara ningun requisito imprescindible"

    codigos = set(CODIGO.findall(ficha))
    usados, malos = set(), []
    for escenario in matriz:
        if not escenario["cubre"]:
            malos.append(f"{escenario['id']}: no cubre nada")
        for codigo in escenario["cubre"]:
            usados.add(codigo)
            if codigo not in codigos:
                malos.append(f"{escenario['id']}: {codigo} no esta en la ficha")
    exigidos = set(CODIGO.findall(declarado[1]))
    sin = sorted(exigidos - usados)
    if sin:
        malos.append(f"imprescindibles sin escenario: {sin}")
    if malos:
        return False, "; ".join(malos)
    return True, f"{len(usados)} requisitos, con los imprescindibles"



def registro_vigente(matriz, ruta):
    """MAT-4: la huella del registro es la de la matriz que se acaba de cargar."""
    try:
        texto = ruta.read_text(encoding="utf-8")
    except OSError:
        return False, f"no existe {ruta}"
    encontrada = HUELLA.search(texto)
    if not encontrada:
        return False, "el registro no trae huella"
    actual = huella(matriz)
    if encontrada.group(1) != actual:
        return False, f"huella {encontrada.group(1)}, la matriz es {actual}"
    return True, f"registro de la matriz {actual}"


def clasificadas(resultados):
    """MAT-5: la única falla que se acepta es una limitación con decisión."""
    malos = []
    for resultado in resultados:
        if resultado["resultado"] == "PASA":
            continue
        hallazgo = resultado["hallazgo"]
        if not hallazgo or hallazgo["clasificacion"] not in CLASIFICACIONES:
            malos.append(f"{resultado['id']}: falla sin clasificar")
        elif hallazgo["clasificacion"] != "limitacion":
            malos.append(f"{resultado['id']}: {hallazgo['clasificacion']} abierta")
        elif len(hallazgo["decision"]) < MIN_DECISION:
            malos.append(f"{resultado['id']}: decision demasiado corta")
    if malos:
        return False, "; ".join(malos)
    fallas = sum(resultado["resultado"] == "FALLA" for resultado in resultados)
    if fallas == 0:
        return True, "ninguna falla"
    return True, f"{fallas} limitacion(es) declarada(s)"


def sin_errores_5xx(resultados):
    """MAT-6: ningún escenario provoca un error interno del servicio."""
    malos = [resultado["id"] for resultado in resultados if resultado["estado"] >= 500]
    if malos:
        return False, f"respuestas 5xx en {malos}"
    return True, "ningun escenario provoca un 5xx"


def main(argumentos):
    """Ejecuta la matriz, aplica las seis reglas e imprime una línea por regla."""
    nombre = valor(argumentos, "--matriz", "matriz_pruebas")
    matriz = cargar(nombre)
    cliente = abrir_cliente(matriz)
    try:
        resultados = ejecutar(cliente, matriz)
    finally:
        cerrar = getattr(cliente, "close", None)
        if cerrar:
            cerrar()

    comprobaciones = [
        ("MAT-1", "estructura", estructura(matriz)),
        ("MAT-2", "esperado claro", esperado_verificable(matriz)),
        ("MAT-3", "trazabilidad", trazabilidad(matriz)),
        ("MAT-4", "registro vigente", registro_vigente(matriz, registro_de(nombre))),
        ("MAT-5", "fallas clasificadas", clasificadas(resultados)),
        ("MAT-6", "sin errores 5xx", sin_errores_5xx(resultados)),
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
    sys.exit(main(sys.argv[1:]))
