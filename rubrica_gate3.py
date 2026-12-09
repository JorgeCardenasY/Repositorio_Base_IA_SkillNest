"""Rúbrica del Gate 3: criterios, pesos, exigencia y lo que no se compensa.

Los pesos y la exigencia son los de la Matriz DI del programa: ocho dimensiones
que suman 100 sobre una escala de 1,0 a 7,0 con 60 % de exigencia, de modo que
60 puntos de 100 equivalen a la nota 4,0, la mínima para aprobar. El 80 % que a
veces se nombra no es el umbral de este Gate: es el piso del cinturón naranjo,
que se calcula al cierre del programa sobre la nota final de los tres gates
(20 %, 35 % y 45 %).

Los criterios no compensables son una **propuesta** del equipo de diseño
instruccional que el validador todavía debe confirmar: ``U3.7-03`` enumera tres y
anuncia cuatro, y el §7.2 del ROADMAP deja escrito que falta la confirmación
oficial del cuarto. Por eso viven aquí como datos: si el programa los ajusta, se
cambian en este archivo y ``verificar_gate3.py`` no se toca. Este módulo no puede
escribir «APROBADO»: solo calcula puntos y dice si se alcanza el umbral.

Cada criterio declara sus ``fuentes``, y cada fuente dice qué comprobación la
produce y con qué verificador. Así el informe del Gate 3 puede enseñar de dónde
sale cada punto, en vez de pedir que se le crea.

Uso:
    python rubrica_gate3.py
"""

UMBRAL = 60
NOTA_MINIMA = 4.0
PUNTOS_TOTALES = 100

# La nota se calcula por tramos: 0 puntos = 1,0; 60 = 4,0; 100 = 7,0. Dos rectas
# con pendiente distinta, porque el tramo que aprueba es más exigente que el que
# no aprueba: un punto vale lo mismo en los dos, pero la escala no es lineal.
PENDIENTE_BAJO = (NOTA_MINIMA - 1.0) / UMBRAL
PENDIENTE_ALTO = (7.0 - NOTA_MINIMA) / (PUNTOS_TOTALES - UMBRAL)

FUENTES = {
    "ficha": {
        "descripcion": "la ficha de diseño con sus cinco secciones",
        "verificador": "verificar_ficha_completa.py",
        "comando": "python verificar_ficha_completa.py",
    },
    "decisiones": {
        "descripcion": "las decisiones y las limitaciones, cruzadas con el código",
        "verificador": "verificar_decisiones.py",
        "comando": "python verificar_decisiones.py",
    },
    "frio": {
        "descripcion": "el README sobre un clon limpio, sin nada sin confirmar",
        "verificador": "probar_en_frio.py",
        "comando": "python probar_en_frio.py",
    },
    "demo": {
        "descripcion": "los siete pasos de la demostración, ejecutados",
        "verificador": "ensayo_demo.py",
        "comando": "python ensayo_demo.py",
    },
    "stack": {
        "descripcion": "la composición levantada, sana y apagada sin restos",
        "verificador": "verificar_stack.py",
        "comando": "python verificar_stack.py",
    },
    "ejecucion": {
        "descripcion": "los escenarios de extremo a extremo y su bitácora",
        "verificador": "verificar_ejecucion.py",
        "comando": "python verificar_ejecucion.py",
    },
    "mitigaciones": {
        "descripcion": "los ataques de la matriz contra el servicio",
        "verificador": "verificar_mitigaciones.py",
        "comando": "python verificar_mitigaciones.py",
    },
    "ia": {
        "descripcion": "la matriz del modelo y la evidencia de cada riesgo",
        "verificador": "verificar_riesgos.py",
        "comando": "python verificar_riesgos.py",
    },
    "servicio": {
        "descripcion": "los criterios CA-01 a CA-04 con el cliente de pruebas",
        "verificador": "verificar_servicio.py",
        "comando": "python verificar_servicio.py",
    },
    "api_md": {
        "descripcion": "la referencia de la API al día con el contrato",
        "verificador": "generar_api_md.py",
        "comando": "python generar_api_md.py --comprobar",
    },
    "dockerfile": {
        "descripcion": "las siete reglas del Dockerfile, en las dos imágenes",
        "verificador": "verificar_dockerfile.py",
        "comando": "python verificar_dockerfile.py",
    },
    "compose": {
        "descripcion": "la composición con dos servicios y sin latest",
        "verificador": "verificar_entrega.py",
        "comando": "python verificar_entrega.py",
    },
    "pytest": {
        "descripcion": "la suite de pruebas del repositorio",
        "verificador": "pytest",
        "comando": "python -m pytest -q",
    },
    "matriz": {
        "descripcion": "la Matriz de Pruebas y la vigencia de su registro",
        "verificador": "verificar_matriz.py",
        "comando": "python verificar_matriz.py",
    },
    "parciales": {
        "descripcion": "las pruebas parciales y su aislamiento",
        "verificador": "verificar_parciales.py",
        "comando": "python verificar_parciales.py",
    },
    "riesgos": {
        "descripcion": "la matriz de riesgos y la evidencia de cada fila",
        "verificador": "verificar_riesgos.py",
        "comando": "python verificar_riesgos.py",
    },
    "secretos": {
        "descripcion": "los secretos, en el repositorio y en la imagen",
        "verificador": "buscar_secretos.py",
        "comando": "python buscar_secretos.py",
    },
    "registro": {
        "descripcion": "el registro de la ejecución completa y su commit",
        "verificador": "verificar_registro.py",
        "comando": "python verificar_registro.py",
    },
    "readme": {
        "descripcion": "las ocho reglas del README y la suite que cita",
        "verificador": "verificar_readme.py",
        "comando": "python verificar_readme.py",
    },
    "transferencia": {
        "descripcion": "la prueba de transferencia y sus arreglos",
        "verificador": "verificar_transferencia.py",
        "comando": "python verificar_transferencia.py",
    },
    "guion": {
        "descripcion": "el guion de la defensa y su duración medida",
        "verificador": "medir_guion.py",
        "comando": "python medir_guion.py",
    },
    "respaldo": {
        "descripcion": "el respaldo de la demo, al día",
        "verificador": "ensayo_demo.py",
        "comando": "python ensayo_demo.py --comprobar",
    },
}



def nota(puntos: float) -> float:
    """Convierte puntos de 0 a 100 a la nota 1,0-7,0 de la Matriz DI.

    60 puntos son 4,0 y 100 son 7,0; por debajo del umbral, 0 puntos son 1,0.
    """
    puntos = max(0.0, min(PUNTOS_TOTALES, float(puntos)))
    if puntos <= UMBRAL:
        return round(1.0 + puntos * PENDIENTE_BAJO, 1)
    return round(NOTA_MINIMA + (puntos - UMBRAL) * PENDIENTE_ALTO, 1)


CRITERIOS = [
    {
        "id": "C1",
        "nombre": "Problema, requerimientos y arquitectura",
        "peso": 10,
        "fuentes": ["ficha", "decisiones"],
    },
    {
        "id": "C2",
        "nombre": "Funcionamiento end-to-end",
        "peso": 25,
        "fuentes": ["frio", "demo", "stack", "ejecucion"],
    },
    {
        "id": "C3",
        "nombre": "Integración IA, orquestación y RAG",
        "peso": 15,
        "fuentes": ["mitigaciones", "ia"],
    },
    {
        "id": "C4",
        "nombre": "Backend FastAPI y Docker",
        "peso": 15,
        "fuentes": ["servicio", "api_md", "dockerfile", "compose"],
    },
    {
        "id": "C5",
        "nombre": "QA, pruebas y evaluación de calidad",
        "peso": 10,
        "fuentes": ["pytest", "matriz", "parciales"],
    },
    {
        "id": "C6",
        "nombre": "Seguridad, riesgos y trazabilidad",
        "peso": 10,
        "fuentes": ["riesgos", "secretos", "registro"],
    },
    {
        "id": "C7",
        "nombre": "Documentación técnica",
        "peso": 5,
        "fuentes": ["readme", "transferencia"],
    },
    {
        "id": "C8",
        "nombre": "Demo y defensa técnica",
        "peso": 10,
        "fuentes": ["guion", "demo", "respaldo"],
    },
]

# Los cuatro no compensables: si uno falla, no se aprueba aunque el resto sume.
# El cuarto es el que el ROADMAP deja pendiente de confirmación oficial (§7.2).
NO_COMPENSABLES = [
    {
        "id": "NC-1",
        "nombre": "La solución se ejecuta de punta a punta en el entorno contenerizado",
        "fuentes": ["frio", "demo", "stack", "ejecucion"],
    },
    {
        "id": "NC-2",
        "nombre": "El servicio expone endpoints funcionales y validados",
        "fuentes": ["servicio"],
    },
    {
        "id": "NC-3",
        "nombre": "La demo se ejecuta en vivo sobre la solución construida, no grabada",
        "fuentes": [],
        "evaluador": "Que la demostración corra en vivo, en la defensa.",
    },
    {
        "id": "NC-4",
        "nombre": "Sin credenciales ni datos reales en el repositorio ni en el corpus",
        "fuentes": ["secretos"],
        "evaluador": "Que los datos del corpus sean simulados.",
        "estado": "propuesta: el §7.2 del ROADMAP deja el cuarto pendiente de confirmación",
    },
]

ENTREGABLES = [
    ("Código y contenedor", ["Dockerfile", "compose.yaml", "servicio/main.py"]),
    ("README técnico", ["README.md"]),
    ("Matrices de prueba y riesgo", ["docs/matriz_pruebas.md", "docs/matriz_riesgos.md"]),
    ("Demo en vivo", ["ensayo_demo.py", "docs/demo_respaldo.md"]),
    ("Presentación ejecutiva", ["docs/defensa.md"]),
]


def verificadores_de(criterio: dict) -> list[str]:
    """Devuelve los verificadores que alimentan un criterio, sin repetir."""
    vistos = []
    for fuente in criterio["fuentes"]:
        verificador = FUENTES[fuente]["verificador"]
        if verificador not in vistos:
            vistos.append(verificador)
    return vistos


if __name__ == "__main__":
    total = sum(criterio["peso"] for criterio in CRITERIOS)
    print(f"Criterios: {len(CRITERIOS)}; pesos: {total}")
    for criterio in CRITERIOS:
        print(f"{criterio['id']} ({criterio['peso']:2}) {criterio['nombre']}: "
              f"{', '.join(verificadores_de(criterio))}")
    print(f"\nUmbral: {UMBRAL} puntos -> nota {nota(UMBRAL)}")
    print(f"0 puntos -> {nota(0)}; 100 puntos -> {nota(100)}")
    print(f"No compensables: {len(NO_COMPENSABLES)}")
    for bloqueado in NO_COMPENSABLES:
        print(f"{bloqueado['id']} {bloqueado['nombre']}")
