# rubrica_gate3.py

**Ubicación:** [`rubrica_gate3.py`](../../rubrica_gate3.py)

## Qué hace

La rúbrica del Gate 3 como datos: ocho criterios con su peso (suman 100), el umbral de 60 puntos, la conversión a la nota 1,0-7,0 y los cuatro criterios no compensables. Cada criterio declara sus fuentes de evidencia, y cada fuente dice qué comprobación la produce y con qué verificador, para que el informe pueda enseñar de dónde sale cada punto.

Los pesos y la exigencia son los de la Matriz DI del programa: escala de 1,0 a 7,0 con 60 % de exigencia, así que 60 puntos son un 4,0. El 80 % que a veces se nombra no es el umbral de este Gate: es el piso del cinturón naranjo, que se calcula al cierre del programa sobre la nota final de los tres gates. Los no compensables son una **propuesta**: `U3.7-03` enumera tres y anuncia cuatro, y el §7.2 del ROADMAP deja el cuarto pendiente de confirmación oficial. Por eso `NC-4` lleva su `estado`, y este módulo nunca escribe «APROBADO».

## Uso

```bash
python rubrica_gate3.py
python -c "import rubrica_gate3 as r; print(sum(c['peso'] for c in r.CRITERIOS))"
```

Salida real:

```
Criterios: 8; pesos: 100
C1 (10) Problema, requerimientos y arquitectura: verificar_ficha_completa.py, verificar_decisiones.py
C2 (25) Funcionamiento end-to-end: probar_en_frio.py, ensayo_demo.py, verificar_stack.py, verificar_ejecucion.py
C3 (15) Integración IA, orquestación y RAG: verificar_mitigaciones.py, verificar_riesgos.py
C4 (15) Backend FastAPI y Docker: verificar_servicio.py, generar_api_md.py, verificar_dockerfile.py, verificar_entrega.py
C5 (10) QA, pruebas y evaluación de calidad: pytest, verificar_matriz.py, verificar_parciales.py
C6 (10) Seguridad, riesgos y trazabilidad: verificar_riesgos.py, buscar_secretos.py, verificar_registro.py
C7 ( 5) Documentación técnica: verificar_readme.py, verificar_transferencia.py
C8 (10) Demo y defensa técnica: medir_guion.py, ensayo_demo.py

Umbral: 60 puntos -> nota 4.0
0 puntos -> 1.0; 100 puntos -> 7.0
No compensables: 4
```

## Qué hace por dentro

| Pieza | Qué hace |
| --- | --- |
| `UMBRAL` y `PUNTOS_TOTALES` | 60 sobre 100, los de la Matriz DI |
| `nota(puntos)` | Dos tramos: 0 → 1,0 y 60 → 4,0 por debajo; 60 → 4,0 y 100 → 7,0 por encima |
| `FUENTES` | Cada fuente con su descripción, su verificador y el comando que lo corre |
| `CRITERIOS` | C1 a C8 con nombre, peso y claves de `FUENTES` |
| `NO_COMPENSABLES` | NC-1 a NC-4; dos llevan `evaluador` porque una parte ningún programa puede comprobarla, y NC-4 lleva su `estado` de propuesta |
| `ENTREGABLES` | Los cinco grupos de lo que se entrega, con sus rutas |
| `verificadores_de()` | Devuelve los verificadores de un criterio sin repetir, y es lo que usa `verificar_gate3.py` |

## Ojo con

- **Una rúbrica en código no aprueba nada.** Este módulo calcula puntos y dice si se alcanza el umbral; la decisión y lo que solo un evaluador confirma quedan fuera, en `docs/gate3.md`, que tampoco escribe «APROBADO».
- **Los no compensables son propuesta, no verdad revelada.** Si el validador cambia los cuatro, se cambia `NO_COMPENSABLES` y no se toca `verificar_gate3.py`: esa separación es el motivo de que estén aquí.
- **`C8` mide un guion que todavía no existe en este punto del trabajo.** La fuente `guion` apunta a `medir_guion.py`, que existe con el ritmo y las funciones; el guion de la defensa se escribe después y el verificador lo comprobará entonces.
- **Un criterio con peso no es un criterio con fuente:** si una fuente no se puede ejecutar, el criterio no vale por sí solo. `verificar_gate3.py` baja el criterio a cero cuando su evidencia falla, en lugar de repartir los puntos.

Atte.-</br>
_Jorge Cárdenas Yañez_
