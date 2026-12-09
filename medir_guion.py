"""Ritmo de exposición y comprobación del guion de la defensa (U3.7-01, U3.7-02).

Un guion de ocho minutos no se mide a ojo: se cuenta lo que se va a decir y se
compara con el tiempo disponible. Este módulo tiene la cifra que lo hace posible
—cuántas palabras por minuto se hablan—, las operaciones que la usan y nueve
comprobaciones sobre ``docs/defensa.md``: que las cinco partes estén y sumen
ocho minutos, que cada una quepa en su tope, que la demo que anuncia sea la de
``ensayo_demo.PASOS`` y que sus cifras coincidan con las del repositorio.

La cifra es una **estimación declarada**, no una medición: 130 palabras por
minuto es un ritmo de exposición tranquilo en español. Si en el ensayo real se
habla más rápido o más lento, se corrige aquí y todo lo que mide cambia a la vez.

Uso:
    python medir_guion.py
    python -c "import medir_guion; print(medir_guion.hablado('texto'))"
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

PALABRAS_POR_MINUTO = 130
MINUTOS_TOTALES = 8
RAIZ = Path(__file__).resolve().parent
GUION = RAIZ / "docs" / "defensa.md"

# "## 3. Riesgos y límites (2 min)" -> (3, "Riesgos y límites", 2)
PARTE = re.compile(r"^## (\d)\. (.+?) \((\d+) min\)$", re.MULTILINE)
PASO = re.compile(r"`(PASO-\d)` ([^:\n]+):")
CIFRA = re.compile(r"(\d+) (endpoints|documentos|fragmentos|verificadores|pruebas|fichas|pasos)\b")


def palabras(texto: str) -> int:
    """Cuenta las palabras de un texto, sin contar espacios en blanco de más."""
    return len((texto or "").split())


def segundos_hablados(texto: str) -> float:
    """Devuelve los segundos que se tarda en decir ``texto`` a este ritmo."""
    return palabras(texto) * 60 / PALABRAS_POR_MINUTO


def hablado(texto: str) -> float:
    """Devuelve los minutos que se tarda en decir ``texto`` a este ritmo."""
    return palabras(texto) / PALABRAS_POR_MINUTO


def formatear(segundos: float) -> str:
    """Formatea una duración: ``"0,8 s"``, ``"47 s"`` o ``"1 min 05 s"``."""
    if segundos < 10:
        return f"{segundos:.1f} s".replace(".", ",")
    total = int(round(segundos))
    minutos, resto = divmod(total, 60)
    if not minutos:
        return f"{resto} s"
    return f"{minutos} min {resto:02d} s"


def secciones_del_guion(texto: str) -> list[dict]:
    """Devuelve las partes del guion con su número, título, tope y cuerpo."""
    partes = []
    encontrados = list(PARTE.finditer(texto))
    for indice, encontrado in enumerate(encontrados):
        inicio = encontrado.end()
        siguiente = texto.find("\n## ", inicio)
        fin = siguiente if siguiente != -1 else len(texto)
        partes.append({
            "numero": int(encontrado.group(1)),
            "titulo": encontrado.group(2).strip(),
            "minutos": int(encontrado.group(3)),
            "cuerpo": texto[inicio:fin].strip(),
        })
    return partes


def cuerpo_de(partes: list[dict], numero: int) -> str:
    """Devuelve el cuerpo de la parte ``numero``, o cadena vacía si no está."""
    for parte in partes:
        if parte["numero"] == numero:
            return parte["cuerpo"]
    return ""


def _cifra_del_readme(patron: str) -> int | None:
    """Lee una cifra del README con su patrón; None si no está."""
    texto = (RAIZ / "README.md").read_text(encoding="utf-8")
    encontrado = re.search(patron, texto)
    return int(encontrado.group(1)) if encontrado else None


def cifras_reales() -> dict[str, int | None]:
    """Las cifras que el guion puede citar, leídas de donde viven de verdad."""
    import ensayo_demo
    import verificar_todo

    main = (RAIZ / "servicio" / "main.py").read_text(encoding="utf-8")
    return {
        "endpoints": len(re.findall(r"^@app\.(?:get|post)\(", main, re.MULTILINE)),
        "documentos": len(list((RAIZ / "datos" / "corpus_hotel").glob("*.md"))),
        "chunks": _cifra_del_readme(r"(\d+) chunks"),
        "verificadores": len(verificar_todo.VERIFICADORES),
        "pruebas": _cifra_del_readme(r"(\d+) pasan"),
        "fichas": _cifra_del_readme(r"(\d+) fichas"),
        "pasos": len(ensayo_demo.PASOS),
    }


SINONIMOS = {
    "endpoints": "endpoints",
    "documentos": "documentos",
    "fragmentos": "chunks",
    "verificadores": "verificadores",
    "pruebas": "pruebas",
    "fichas": "fichas",
    "pasos": "pasos",
}


def _rutas_citadas(texto: str) -> list[str]:
    """Rutas entre comillas invertidas que deberían existir en el repositorio."""
    candidatas = re.findall(r"`([^`]+)`", texto)
    return [
        ruta for ruta in candidatas
        if ruta.endswith((".py", ".md", ".yaml", ".json", ".jsonl"))
        or ruta.startswith(("docs/", "src/", "servicio/", "tests/"))
    ]


def comprobar(texto: str | None = None) -> list[tuple[str, bool, str]]:
    """Ejecuta las nueve comprobaciones del guion y devuelve su resultado."""
    import ensayo_demo
    import verificar_todo

    texto = texto if texto is not None else GUION.read_text(encoding="utf-8")
    partes = secciones_del_guion(texto)
    reales = cifras_reales()
    comprobaciones = []

    numeros = [parte["numero"] for parte in partes]
    comprobaciones.append((
        "GUION-1 cinco partes en orden",
        numeros == [1, 2, 3, 4, 5],
        f"partes {numeros}" if numeros else "no se encontró ninguna parte",
    ))

    suma = sum(parte["minutos"] for parte in partes)
    comprobaciones.append((
        "GUION-2 los minutos suman ocho",
        suma == MINUTOS_TOTALES,
        f"suman {suma} min",
    ))

    largas = [
        f"{parte['numero']}: {palabras(parte['cuerpo'])} palabras para {parte['minutos']} min"
        for parte in partes
        if palabras(parte["cuerpo"]) > parte["minutos"] * PALABRAS_POR_MINUTO
    ]
    comprobaciones.append((
        "GUION-3 cada parte cabe en su tiempo",
        not largas,
        "; ".join(largas) if largas else "todas por debajo de su tope",
    ))

    vacias = [str(parte["numero"]) for parte in partes if palabras(parte["cuerpo"]) < 20]
    comprobaciones.append((
        "GUION-4 ninguna parte está vacía",
        not vacias and len(partes) == 5,
        f"vacías: {', '.join(vacias)}" if vacias else "las cinco tienen texto",
    ))

    demo = cuerpo_de(partes, 4)
    citados = sorted(set(re.findall(r"PASO-\d", demo)))
    esperados = [paso["id"] for paso in ensayo_demo.PASOS]
    comprobaciones.append((
        "GUION-5 la demo cita los siete pasos",
        citados == sorted(esperados),
        f"cita {len(citados)} de {len(esperados)}",
    ))

    titulos = {paso["id"]: paso["titulo"] for paso in ensayo_demo.PASOS}
    anunciados = dict(PASO.findall(demo))
    distintos = [
        identificador for identificador, titulo in titulos.items()
        if anunciados.get(identificador, "").strip() != titulo
    ]
    comprobaciones.append((
        "GUION-6 la demo coincide con ensayo_demo.PASOS",
        not distintos and len(anunciados) == len(titulos),
        f"no coinciden: {', '.join(distintos)}" if distintos else "mismos pasos y títulos",
    ))

    vistas = {sustantivo: numero for numero, sustantivo in CIFRA.findall(texto)}
    malas = []
    for sustantivo, numero in vistas.items():
        clave = SINONIMOS[sustantivo]
        real = reales.get(clave)
        if real is not None and int(numero) != real:
            malas.append(f"{numero} {sustantivo} y son {real}")
    comprobaciones.append((
        "GUION-7 las cifras coinciden con el repositorio",
        not malas and bool(vistas),
        "; ".join(malas) if malas else f"{len(vistas)} cifras comprobadas",
    ))

    rutas = sorted(set(_rutas_citadas(texto)))
    ausentes = [ruta for ruta in rutas if not (RAIZ / ruta).exists()]
    comprobaciones.append((
        "GUION-8 las rutas citadas existen",
        not ausentes and bool(rutas),
        f"faltan: {', '.join(ausentes)}" if ausentes else f"{len(rutas)} rutas",
    ))

    total = sum(hablado(parte["cuerpo"]) for parte in partes)
    comprobaciones.append((
        "GUION-9 el total hablado cabe en ocho minutos",
        total <= MINUTOS_TOTALES,
        f"{total:.1f} min hablados de {MINUTOS_TOTALES}",
    ))

    return comprobaciones


def main() -> int:
    if not GUION.exists():
        print(f"FALLA no existe {GUION.name}")
        return 1

    partes = secciones_del_guion(GUION.read_text(encoding="utf-8"))
    print(f"{'parte':>5}  {'palabras':>8}  {'tope':>5}  {'hablado':>8}  título")
    for parte in partes:
        dichas = palabras(parte["cuerpo"])
        print(f"{parte['numero']:>5}  {dichas:>8}  {parte['minutos'] * PALABRAS_POR_MINUTO:>5}  "
              f"{hablado(parte['cuerpo']):>7.1f} m  {parte['titulo']}")
    print()

    resultados = comprobar()
    cumplidas = 0
    for nombre, ok, detalle in resultados:
        print(f"{'PASA ' if ok else 'FALLA'} {nombre} -> {detalle}")
        cumplidas += 1 if ok else 0
    print()
    print(f"{cumplidas} de {len(resultados)} comprobaciones cumplidas")
    return 0 if cumplidas == len(resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
