"""Verifica el servicio contra los criterios de aceptación de la ficha propia.

Usa el cliente de pruebas de FastAPI, que llama a la aplicación directamente y
sin servidor: no hace falta levantar uvicorn para comprobar los criterios.

Las dos primeras comprobaciones revisan la documentación y las cuatro
siguientes son los criterios CA-01 a CA-04 de docs/ficha_diseno_funcional.md,
no los de la ficha de ejemplo de la lección.

Uso:
    python verificar_servicio.py
"""

from fastapi.testclient import TestClient

from servicio.main import app

cliente = TestClient(app)

PREGUNTA = "¿A qué hora puedo hacer el check-in?"
PREGUNTA_FUERA = "¿Tienen servicio de traslado al aeropuerto?"

# CA-01, CA-02 y CA-03 miran el mismo dato desde tres ángulos: forma de la
# respuesta, horario y fuente. Una sola llamada los alimenta a los tres, para
# no pagar tres veces la misma generación.
_cache: dict[str, object] = {}


def respuesta_checkin():
    """Devuelve (y guarda) la respuesta a la pregunta del check-in."""
    if "checkin" not in _cache:
        _cache["checkin"] = cliente.post("/consulta", json={"pregunta": PREGUNTA})
    return _cache["checkin"]


def esquema():
    """El documento OpenAPI que publica el servicio."""
    return cliente.get("/openapi.json").json()


def docs_navegables():
    """DOC-1: /docs responde y lista las rutas del servicio."""
    r = cliente.get("/docs")
    if r.status_code != 200:
        return False, f"/docs responde {r.status_code}"
    return True, f"rutas documentadas: {sorted(esquema()['paths'])}"


def campos_documentados():
    """DOC-2: todos los modelos del contrato describen sus campos."""
    esquemas = esquema()["components"]["schemas"]
    modelos = ("Consulta", "Respuesta", "Documento", "Salud", "Error", "CampoInvalido")
    sin = [
        f"{nombre}.{campo}"
        for nombre in modelos
        for campo, datos in esquemas[nombre]["properties"].items()
        if "description" not in datos
    ]
    if sin:
        return False, f"sin descripcion: {sin}"
    return True, "todos los campos tienen descripcion"


def ca_01():
    """CA-01 (RF-01): 200 y el cuerpo trae respuesta y fuentes."""
    r = respuesta_checkin()
    datos = r.json()
    ok = r.status_code == 200 and set(datos) == {"respuesta", "fuentes"}
    return ok, f"estado {r.status_code}, campos {sorted(datos)}"


def ca_02():
    """CA-02 (RF-02): la respuesta contiene el horario que declara el corpus."""
    datos = respuesta_checkin().json()
    ok = "15:00" in datos["respuesta"]
    return ok, f"respuesta: {datos['respuesta'][:120]}"


def ca_03():
    """CA-03 (RF-03): fuentes incluye el documento del que sale el dato."""
    datos = respuesta_checkin().json()
    ok = "03_horarios.md" in datos["fuentes"]
    return ok, f"fuentes: {datos['fuentes']}"


def ca_04():
    """CA-04 (RF-04): fuera del corpus no inventa ni cita fuentes."""
    r = cliente.post("/consulta", json={"pregunta": PREGUNTA_FUERA})
    datos = r.json()
    declarado = any(
        marca in datos["respuesta"].lower()
        for marca in ("no encuentro", "no tengo informacion", "no dispongo")
    )
    ok = r.status_code == 200 and datos["fuentes"] == [] and declarado
    return ok, f"estado {r.status_code}, fuentes: {datos['fuentes']}"


COMPROBACIONES = [
    ("DOC-1", "documentacion en /docs", docs_navegables),
    ("DOC-2", "campos documentados", campos_documentados),
    ("CA-01", "respuesta con respuesta y fuentes", ca_01),
    ("CA-02", "horario 15:00 en la respuesta", ca_02),
    ("CA-03", "fuente 03_horarios.md", ca_03),
    ("CA-04", "fuera del corpus: no inventa", ca_04),
]


def ejecutar(comprobaciones):
    """Corre cada comprobación e informa; una excepción cuenta como falla."""
    cumplidas = 0
    for id_, descripcion, prueba in comprobaciones:
        try:
            ok, evidencia = prueba()
        except Exception as error:
            ok = False
            evidencia = f"error: {type(error).__name__}({error})"
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    print(f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return cumplidas == len(comprobaciones)


if __name__ == "__main__":
    raise SystemExit(0 if ejecutar(COMPROBACIONES) else 1)
