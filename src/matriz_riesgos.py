"""Matriz de riesgos del chatbot RAG del Hotel Amaru (U2.7-06, Bloque 32).

Cada fila es un riesgo concreto del sistema que existe en este repositorio, con
probabilidad e impacto de 1 a 5, su puntaje y su categoría. La mitigación cita
el bloque y el fichero donde está construida; cuando no existe, se declara
explícitamente en ``estado_mitigacion`` en vez de darla por hecha.

Regla que la matriz tiene que cumplir siempre: todo riesgo ALTO o CRÍTICO lleva
un punto de supervisión humana. ``riesgos_sin_supervision`` la verifica.

Los puntajes salen de la evidencia recogida en la unidad 2.2 (corrida de 22
casos y revisión manual de 12 respuestas): el f1 más alto de esa corrida lo
obtuvo un teléfono inventado, y dos respuestas de la misma corrida dieron
direcciones incompatibles. Eso pesa en la probabilidad de las dos primeras filas.

Uso:
    python src/matriz_riesgos.py
"""


def puntaje_riesgo(probabilidad, impacto):
    return probabilidad * impacto


def categoria_riesgo(puntaje):
    if puntaje >= 15:
        return "CRITICO"
    if puntaje >= 9:
        return "ALTO"
    if puntaje >= 4:
        return "MEDIO"
    return "BAJO"


def esta_en_el_limite(probabilidad, impacto):
    """Marca las filas que cambian de categoría con un punto de diferencia.

    Ojo con la lectura: con estos umbrales (BAJO < 4 <= MEDIO < 9 <= ALTO
    < 15 <= CRITICO) casi cualquier fila está al límite, porque los saltos de
    banda son de un solo punto de puntaje. La marca no dice que la estimación
    esté mal: dice que mover la probabilidad o el impacto un punto cambia la
    categoría, así que esa fila conviene que la revise otra persona.
    """
    categoria_actual = categoria_riesgo(puntaje_riesgo(probabilidad, impacto))
    vecinos = [
        (probabilidad + 1, impacto), (probabilidad - 1, impacto),
        (probabilidad, impacto + 1), (probabilidad, impacto - 1),
    ]
    for prob, imp in vecinos:
        if not (1 <= prob <= 5 and 1 <= imp <= 5):
            continue
        if categoria_riesgo(puntaje_riesgo(prob, imp)) != categoria_actual:
            return True
    return False


def construir_matriz():
    """Devuelve las filas con puntaje, categoría y marca de límite calculados."""
    riesgos = [
        {
            "riesgo": (
                "Telefono o direccion inventados en la respuesta al huesped: "
                "el dato no esta en el corpus y el modelo lo completa igual"
            ),
            "probabilidad": 5,
            "impacto": 4,
            "mitigacion": (
                "Respuesta con fuentes[] citadas y revision manual de la muestra "
                "(Bloques 17-18, src/revision_manual.py, docs/limites_metrica.md): "
                "detecta el problema, no lo previene"
            ),
            "estado_mitigacion": "parcial",
            "punto_supervision": (
                "Recepcion confirma los datos de contacto antes de publicarlos en "
                "el corpus; toda respuesta con fuentes vacias se revisa a mano"
            ),
        },
        {
            "riesgo": (
                "Servicios o carta del restaurant inventados: el modelo enumera "
                "una oferta que el hotel no publica"
            ),
            "probabilidad": 5,
            "impacto": 3,
            "mitigacion": (
                "SIN mitigacion implementada: el prompt v2 deriva a recepcion, pero "
                "no hay validador de respuesta que lo compruebe"
            ),
            "estado_mitigacion": "pendiente",
            "punto_supervision": (
                "Muestra semanal de respuestas revisada con la rubrica de "
                "src/revision_manual.py antes de dar la version por buena"
            ),
        },
        {
            "riesgo": (
                "Inyeccion de prompt a traves de un documento indexado, por ejemplo "
                "un ticket de soporte con instrucciones dentro"
            ),
            "probabilidad": 3,
            "impacto": 4,
            "mitigacion": (
                "Filtro de patrones sobre el contexto recuperado antes del prompt y "
                "delimitacion del contexto (Bloque 31, src/logging_rag.py:96-116; "
                "Bloque 32, src/registro_prompts.py)"
            ),
            "estado_mitigacion": "implementada",
            "punto_supervision": (
                "El evento documento_descartado_por_inyeccion se revisa a mano antes "
                "de reindexar el documento marcado"
            ),
        },
        {
            "riesgo": (
                "Tarifa o servicio desactualizado en el indice: el chunk viejo sigue "
                "recuperandose despues de que el hotel cambio el dato"
            ),
            "probabilidad": 3,
            "impacto": 3,
            "mitigacion": (
                "Chunking con ids y metadata de vigencia (Bloque 25); falta el "
                "reindexado automatico al cambiar la ficha"
            ),
            "estado_mitigacion": "parcial",
            "punto_supervision": (
                "Revision humana de la ficha y de los ids afectados antes de reindexar"
            ),
        },
        {
            "riesgo": (
                "Dataset de tuning desbalanceado: la categoria mayoritaria domina y el "
                "modelo aprende a clasificar de mas esa etiqueta"
            ),
            "probabilidad": 3,
            "impacto": 3,
            "mitigacion": (
                "Validacion y conteo por categoria antes de lanzar el tuning "
                "(Bloque 29, src/laboratorio_dataset.py:37-75)"
            ),
            "estado_mitigacion": "implementada",
            "punto_supervision": (
                "Revisar el conteo por categoria y firmar el dataset antes de enviarlo"
            ),
        },
        {
            "riesgo": (
                "Datos personales de la conversacion quedan guardados en los logs"
            ),
            "probabilidad": 2,
            "impacto": 4,
            "mitigacion": (
                "Logging sin PII: de la pregunta se guarda longitud y huella, nunca el "
                "texto (Bloque 31, src/logging_rag.py:139-160)"
            ),
            "estado_mitigacion": "implementada",
            "punto_supervision": (
                "Nadie exporta los logs fuera del equipo sin aprobacion de quien "
                "responde por el tratamiento de datos"
            ),
        },
        {
            "riesgo": (
                "Prompt de sistema cambiado sin dejar rastro: no se puede saber que "
                "version genero una respuesta vieja"
            ),
            "probabilidad": 2,
            "impacto": 3,
            "mitigacion": (
                "Registro de versiones con huella, autor, fecha y nota "
                "(Bloque 32, src/registro_prompts.py)"
            ),
            "estado_mitigacion": "implementada",
            "punto_supervision": None,
        },
        {
            "riesgo": (
                "Version nueva de prompt activada en produccion sin aprobacion de "
                "una persona"
            ),
            "probabilidad": 1,
            "impacto": 5,
            "mitigacion": (
                "Punto de supervision con interrupt() y hilo unico por solicitud "
                "(Bloque 32, src/grafo_supervision.py:54-118)"
            ),
            "estado_mitigacion": "implementada",
            "punto_supervision": None,
        },
    ]

    for riesgo in riesgos:
        riesgo["puntaje"] = puntaje_riesgo(riesgo["probabilidad"], riesgo["impacto"])
        riesgo["categoria"] = categoria_riesgo(riesgo["puntaje"])
        riesgo["al_limite"] = esta_en_el_limite(
            riesgo["probabilidad"], riesgo["impacto"]
        )
    return riesgos


def riesgos_sin_supervision(matriz):
    """Devuelve los ALTO y CRITICO que no tienen punto de supervisión."""
    return [
        riesgo for riesgo in matriz
        if riesgo["categoria"] in ("ALTO", "CRITICO")
        and not riesgo["punto_supervision"]
    ]


def mitigaciones_sin_implementar(matriz):
    """Devuelve las filas cuya mitigación no está puesta en el código."""
    return [riesgo for riesgo in matriz if riesgo["estado_mitigacion"] != "implementada"]


if __name__ == "__main__":
    mis_riesgos = construir_matriz()

    for riesgo in sorted(mis_riesgos, key=lambda r: -r["puntaje"]):
        marca = " [AL LIMITE]" if riesgo["al_limite"] else ""
        print(f"{riesgo['categoria']:8} ({riesgo['puntaje']:2}) - "
              f"{riesgo['riesgo'][:70]}{marca}")

    print("\nALTO/CRITICO al limite, para revisar con otra persona:")
    for riesgo in mis_riesgos:
        if riesgo["al_limite"] and riesgo["categoria"] in ("ALTO", "CRITICO"):
            print(" -", riesgo["categoria"], riesgo["puntaje"], "-",
                  riesgo["riesgo"][:70])

    print("\nsin mitigacion implementada:")
    for riesgo in mitigaciones_sin_implementar(mis_riesgos):
        print(" -", riesgo["estado_mitigacion"], "-", riesgo["riesgo"][:70])

    sin_supervision = riesgos_sin_supervision(mis_riesgos)
    print("\nALTO/CRITICO sin punto de supervision:", len(sin_supervision))
