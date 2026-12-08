"""Ejecuta una Matriz de Pruebas del hotel y deja el resultado en un registro.

Uso, desde la raíz del repositorio:

    python ejecutar_matriz.py [--matriz matriz_pruebas]
                              [--url http://127.0.0.1:8000]
                              [--escribir]

Sin ``--url`` la matriz se ejecuta en memoria: no necesita servicio levantado,
ni red, ni clave. Con ``--url`` la misma matriz se lanza contra un servicio real
por red, que es lo que convierte una corrida local en una corrida de verdad.

**Qué se sustituye en la corrida en memoria.** La recuperación real abre el
índice de Chroma y calcula el embedding de la pregunta con Gemini: eso pide red
y gasta cuota, y una matriz que depende de la cuota deja de poder repetirse
mañana. Por eso el ejecutor entrega los fragmentos con un doble declarativo
—``IndiceDeAnclas``—: cada escenario dice el ancla de ``datos/corpus_hotel`` que
la recuperación le habría traído, y el doble devuelve ese chunk real, cortado
con el mismo ``trocear`` del indexador y con la distancia medida para el
check-in (0,42, por debajo del umbral 0,62). Lo que la matriz comprueba es el
contrato HTTP y la cadena desde la recuperación en adelante; la calidad de la
recuperación la miden CA-06 y RNF-02 sobre el índice real, no esta matriz. Con
``--url`` no se sustituye nada.
"""

import hashlib
import importlib
import json
import sys
import time
import unicodedata
from datetime import date
from pathlib import Path
from unittest.mock import patch

CLASIFICACIONES = ("defecto", "expectativa", "limitacion", "entorno")

# La distancia que el índice real dio para la pregunta del check-in en la
# medición de la unidad 3.4: por debajo de ``cadena.UMBRAL_DISTANCIA`` (0,62).
DISTANCIA_DEL_DOBLE = 0.42


def cargar(nombre="matriz_pruebas"):
    """Importa el módulo que define ``MATRIZ`` (el nombre va sin ``.py``)."""
    return importlib.import_module(nombre).MATRIZ


def registro_de(nombre):
    """Devuelve la ruta del registro que corresponde a esa matriz."""
    return Path("docs") / f"{nombre}.md"


def _plano(texto):
    """Normaliza espacios y tildes para comparar textos del corpus."""
    return " ".join(unicodedata.normalize("NFC", texto).split())


def _chunks():
    """Los chunks reales del corpus, cortados con el troceador del indexador."""
    from indexar_corpus import cargar_documentos, trocear

    return trocear(cargar_documentos())


class IndiceDeAnclas:
    """Doble del índice: devuelve el chunk real que contiene el ancla.

    No inventa fragmentos ni distancias por pregunta: el texto y el corte son
    los del corpus y del indexador, y el ancla es la que el escenario declara.
    Si un ancla desaparece del corpus, la corrida falla con el nombre del ancla
    en vez de devolver una lista vacía que parecería una respuesta correcta.
    """

    def __init__(self, anclas, chunks=None):
        self.anclas = {_plano(pregunta): ancla for pregunta, ancla in anclas.items()}
        self.chunks = _chunks() if chunks is None else chunks

    def fragmento(self, ancla):
        """Devuelve el primer chunk del corpus que contiene el ancla."""
        buscado = _plano(ancla)
        for chunk in self.chunks:
            if buscado in _plano(chunk["texto"]):
                return chunk
        raise LookupError(
            f"el ancla {ancla!r} ya no esta en datos/corpus_hotel: "
            "revisa el escenario o el corpus"
        )

    def similarity_search_with_score(self, pregunta, k=3):
        """Pares ``(Document, distancia)`` como los que entrega Chroma."""
        from langchain_core.documents import Document

        ancla = self.anclas.get(_plano(pregunta))
        if not ancla:
            return []
        chunk = self.fragmento(ancla)
        documento = Document(chunk["texto"], metadata={"fuente": chunk["fuente"]})
        return [(documento, DISTANCIA_DEL_DOBLE)]



class ClienteEnMemoria:
    """Cliente de pruebas con el índice sustituido por el doble.

    Envuelve ``TestClient`` y deja el parche activo solo mientras dura cada
    petición: fuera de la petición, el servicio sigue siendo el de siempre.
    """

    def __init__(self, app, indice):
        from fastapi.testclient import TestClient

        self._cliente = TestClient(app)
        self._indice = indice

    def request(self, metodo, ruta, json=None):
        with patch("servicio.cadena.abrir_indice", lambda: self._indice):
            return self._cliente.request(metodo, ruta, json=json)

    def close(self):
        self._cliente.close()


def anclas_de(matriz):
    """Mapa pregunta -> ancla declarada por la matriz.

    Una pregunta sin ancla (o con ``None``) no trae fragmentos: es el caso de la
    pregunta que el corpus no cubre y el de la pregunta que se rechaza antes de
    llegar a la recuperación.
    """
    anclas = {}
    for escenario in matriz:
        pregunta = escenario["peticion"].get("json", {}).get("pregunta")
        if pregunta is not None:
            anclas[pregunta] = escenario.get("ancla")
    return anclas


def abrir_cliente(matriz, url=None):
    """Devuelve un cliente con ``request()``, en memoria o por red."""
    if url:
        import httpx2

        return httpx2.Client(base_url=url, timeout=30)

    from servicio.main import app

    return ClienteEnMemoria(app, IndiceDeAnclas(anclas_de(matriz)))


def motivos_de_falla(esperado, respuesta):
    """Devuelve por qué no se cumple lo esperado (lista vacía: se cumple)."""
    motivos = []
    if respuesta.status_code != esperado["estado"]:
        motivos.append(
            f"estado {respuesta.status_code}, se esperaba {esperado['estado']}"
        )
    for texto in esperado.get("contiene", []):
        if texto not in respuesta.text:
            motivos.append(f"falta {texto!r}")
    for texto in esperado.get("no_contiene", []):
        if texto in respuesta.text:
            motivos.append(f"no debia aparecer {texto!r}")
    if "fuentes" in esperado:
        try:
            fuentes = respuesta.json().get("fuentes")
        except ValueError:
            fuentes = None
        if fuentes != esperado["fuentes"]:
            motivos.append(
                f"fuentes {fuentes}, se esperaba {esperado['fuentes']}"
            )
    return motivos


def ejecutar(cliente, matriz):
    """Ejecuta cada escenario y devuelve un resultado por escenario."""
    resultados = []
    for escenario in matriz:
        peticion = escenario["peticion"]
        inicio = time.perf_counter()
        try:
            respuesta = cliente.request(
                peticion["metodo"], peticion["ruta"], json=peticion.get("json")
            )
            motivos = motivos_de_falla(escenario["esperado"], respuesta)
            estado = respuesta.status_code
        except Exception as error:  # falló el entorno, no el servicio
            motivos = [f"sin respuesta: {type(error).__name__}"]
            estado = 0
        ms = round((time.perf_counter() - inicio) * 1000)
        resultados.append(
            {
                "id": escenario["id"],
                "tipo": escenario["tipo"],
                "estado": estado,
                "ms": ms,
                "resultado": "PASA" if not motivos else "FALLA",
                "motivos": motivos,
                "hallazgo": escenario.get("hallazgo"),
            }
        )
    return resultados


def huella(matriz):
    """Identifica la matriz: cambia si cambia cualquier escenario."""
    texto = json.dumps(matriz, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode()).hexdigest()[:12]


def resumen(resultados):
    """Devuelve cuántos escenarios se cumplen y cuántos son en total."""
    pasan = sum(1 for r in resultados if r["resultado"] == "PASA")
    return pasan, len(resultados)


def imprimir(resultados):
    """Imprime una línea por escenario y la cifra final."""
    for resultado in resultados:
        print(
            f"{resultado['resultado']:5} {resultado['id']} "
            f"{resultado['tipo']:8} {resultado['estado']:3} "
            f"{resultado['ms']:4} ms"
        )
        for motivo in resultado["motivos"]:
            print(f"      -> {motivo}")
    pasan, total = resumen(resultados)


def describir_peticion(peticion):
    """Resume la petición para la columna de la tabla del registro."""
    cuerpo = ""
    if "json" in peticion:
        cuerpo = " " + json.dumps(peticion["json"], ensure_ascii=False)
    texto = f"{peticion['metodo']} {peticion['ruta']}{cuerpo}"
    return texto if len(texto) <= 60 else texto[:57] + "..."


def describir_esperado(esperado):
    """Resume lo esperado para la columna de la tabla del registro."""
    partes = [str(esperado["estado"])]
    for texto in esperado.get("contiene", []):
        partes.append(f"contiene {texto!r}")
    for texto in esperado.get("no_contiene", []):
        partes.append(f"sin {texto!r}")
    if "fuentes" in esperado:
        partes.append(f"fuentes {esperado['fuentes']}")
    return "; ".join(partes)


def describir_hallazgo(hallazgo):
    """Escribe el hallazgo como ``clasificacion: decision``, o vacío."""
    if not hallazgo:
        return ""
    return f"{hallazgo['clasificacion']}: {hallazgo['decision']}"


def escribir_registro(resultados, matriz, ruta):
    """Escribe el registro de la corrida: cabecera, cifra y una fila por ID."""
    pasan, total = resumen(resultados)
    por_id = {escenario["id"]: escenario for escenario in matriz}
    lineas = [
        "# Matriz de Pruebas",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Huella de la matriz: {huella(matriz)}",
        f"Escenarios: {pasan} de {total} cumplidos",
        "",
        "Fragmentos entregados por el doble de anclas de `ejecutar_matriz.py`: ",
        "la corrida no usa red ni cuota. La calidad de la recuperación real la ",
        "miden CA-06 y RNF-02 sobre el índice de `vectorstore/`.",
        "",
        "| ID | Tipo | Escenario | Peticion | Esperado | Cubre "
        "| Resultado | Hallazgo |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for resultado in resultados:
        escenario = por_id[resultado["id"]]
        lineas.append(
            f"| {resultado['id']} | {resultado['tipo']} "
            f"| {escenario['escenario']} "
            f"| `{describir_peticion(escenario['peticion'])}` "
            f"| {describir_esperado(escenario['esperado'])} "
            f"| {', '.join(escenario['cubre'])} "
            f"| {resultado['resultado']} "
            f"| {describir_hallazgo(resultado['hallazgo'])} |"
        )
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def valor(argumentos, opcion, por_omision=None):
    """Lee ``--opcion valor`` de la línea de comandos."""
    if opcion in argumentos:
        return argumentos[argumentos.index(opcion) + 1]
    return por_omision


def main(argumentos):
    """Ejecuta la matriz pedida y, si se pide, escribe su registro."""
    nombre = valor(argumentos, "--matriz", "matriz_pruebas")
    matriz = cargar(nombre)
    cliente = abrir_cliente(matriz, valor(argumentos, "--url"))
    try:
        resultados = ejecutar(cliente, matriz)
    finally:
        cerrar = getattr(cliente, "close", None)
        if cerrar:
            cerrar()

    imprimir(resultados)
    if "--escribir" in argumentos:
        ruta = registro_de(nombre)
        escribir_registro(resultados, matriz, ruta)
        print(f"Registro escrito en {ruta}")

    pasan, total = resumen(resultados)
    return 0 if pasan == total else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

    print(f"\nEscenarios: {pasan} de {total} cumplidos")
