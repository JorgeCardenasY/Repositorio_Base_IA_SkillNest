# matriz_riesgos.py (src)

**Ubicación:** [`src/matriz_riesgos.py`](../../src/matriz_riesgos.py)

## Qué hace

Construye la matriz de riesgos del chatbot con probabilidad e impacto de 1 a 5, calcula puntaje y categoría, y marca las filas que están al límite de banda. No es una tabla escrita a mano: cada fila cita el bloque y el fichero donde vive su mitigación, y cuando esa mitigación no existe lo declara en `estado_mitigacion` en vez de darla por hecha.

La matriz tiene una regla que se comprueba sola: **todo riesgo ALTO o CRÍTICO lleva un punto de supervisión humana**. `riesgos_sin_supervision()` devuelve los que no lo tienen, y el `__main__` lo imprime al final; hoy son cero.

## Uso

```bash
python src/matriz_riesgos.py
```

Salida real (ocho filas ordenadas por puntaje y los dos resúmenes):

```
CRITICO  (20) - Telefono o direccion inventados en la respuesta al huesped: el dato no
CRITICO  (15) - Servicios o carta del restaurant inventados: el modelo enumera una ofe [AL LIMITE]
ALTO     (12) - Inyeccion de prompt a traves de un documento indexado, por ejemplo un  [AL LIMITE]
ALTO     ( 9) - Tarifa o servicio desactualizado en el indice: el chunk viejo sigue re [AL LIMITE]
ALTO     ( 9) - Dataset de tuning desbalanceado: la categoria mayoritaria domina y el  [AL LIMITE]
MEDIO    ( 8) - Datos personales de la conversacion quedan guardados en los logs [AL LIMITE]
MEDIO    ( 6) - Prompt de sistema cambiado sin dejar rastro: no se puede saber que ver [AL LIMITE]
MEDIO    ( 5) - Version nueva de prompt activada en produccion sin aprobacion de una p [AL LIMITE]

sin mitigacion implementada:
 - parcial - Telefono o direccion inventados en la respuesta al huesped: el dato no
 - pendiente - Servicios o carta del restaurant inventados: el modelo enumera una ofe
 - parcial - Tarifa o servicio desactualizado en el indice: el chunk viejo sigue re

ALTO/CRITICO sin punto de supervision: 0
```

## Qué hace por dentro

| Pieza | Qué hace |
| --- | --- |
| `puntaje_riesgo()` | `probabilidad × impacto` |
| `categoria_riesgo()` | BAJO < 4 ≤ MEDIO < 9 ≤ ALTO < 15 ≤ CRÍTICO |
| `esta_en_el_limite()` | Marca la fila si mover probabilidad o impacto un punto cambia la categoría |
| `construir_matriz()` | Las ocho filas con su mitigación, su evidencia y su punto de supervisión; calcula puntaje, categoría y marca |
| `riesgos_sin_supervision()` | Los ALTO y CRÍTICO sin punto de supervisión: debe devolver una lista vacía |
| `mitigaciones_sin_implementar()` | Las filas cuya mitigación es `parcial` o `pendiente` |

## Ojo con

- **«Al límite» no significa «mal estimado»:** con estos umbrales los saltos de banda son de un punto, así que casi cualquier fila está al límite. La marca dice que conviene que otra persona revise esa fila, no que el número esté mal.
- **Este módulo y `riesgos.py` no son lo mismo:** `riesgos.py` es el catálogo que leen `verificar_riesgos.py` y `matriz_riesgos.py` de la raíz para comprobar la evidencia; este es la versión didáctica del Bloque 32, con su tabla y su cálculo. La matriz publicada es `docs/matriz_riesgos.md`.
- **Los puntajes salen de evidencia, no de intuición:** la corrida de 22 casos y la revisión manual de 12 respuestas de la unidad 2.2 —el f1 más alto lo obtuvo un teléfono inventado, y dos respuestas dieron direcciones incompatibles— pesan en las dos primeras filas.
- **Una mitigación `parcial` no es una mitigación ausente**, pero tampoco está implementada: el resumen las separa para que no se lean como resueltas.

Atte.-</br>
_Jorge Cárdenas Yañez_
