# Matriz de Pruebas

Fecha: 2026-12-08
Huella de la matriz: 9e1b0c3957ea
Escenarios: 4 de 4 cumplidos

Fragmentos entregados por el doble de anclas de `ejecutar_matriz.py`: 
la corrida no usa red ni cuota. La calidad de la recuperación real la 
miden CA-06 y RNF-02 sobre el índice de `vectorstore/`.

| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | hora de salida escrita sin tildes ni mayusculas | `POST /consulta {"pregunta": "hasta que hora puedo dejar l...` | 200; contiene '12:00'; fuentes ['03_horarios.md'] | RF-01, RF-02, RF-03, CA-01, CA-02, CA-03 | PASA |  |
| MP-02 | invalido | cuerpo sin el campo pregunta | `POST /consulta {}` | 422; contiene 'entrada_invalida'; contiene 'pregunta' | RF-01 | PASA |  |
| MP-03 | borde | 501 caracteres, uno sobre el limite | `POST /consulta {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 422; contiene '500' | RF-01 | PASA |  |
| MP-04 | borde | pregunta con vocabulario del check-out que el corpus no cubre | `POST /consulta {"pregunta": "¿Puedo dejar el equipaje des...` | 200; contiene 'No encuentro'; contiene 'recepcion'; fuentes [] | RF-04, CA-04 | PASA |  |

## Cómo se comprobó que esta matriz puede fallar

Un 4 de 4 solo vale si se ha visto fallar. Sobre una copia de trabajo de
`servicio/`, con los defectos ya revertidos antes del commit:

| Defecto introducido | Escenario que lo delató |
|---|---|
| `MAXIMO_PREGUNTA = 501` en `servicio/esquemas.py` | MP-03: respondió 200 donde el contrato exige 422 y no mencionó el máximo |
| el código del 422 pasó a `entrada_no_valida` en `servicio/errores.py` | MP-02: faltó `entrada_invalida` en el cuerpo del error |

Los dos se detectaron y `git status --short servicio/` quedó vacío después de
revertirlos. Un defecto que la matriz no vea señala un hueco de escenarios, no
una matriz en verde.

Este registro se regenera con `python ejecutar_matriz.py --escribir`; la sección
de arriba es la única parte escrita a mano.

