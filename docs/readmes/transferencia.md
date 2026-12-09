# transferencia.py

**Ubicación:** [`transferencia.py`](../../transferencia.py)

## Qué hace

Son los datos de la prueba de transferencia: quién leyó el proyecto, cómo se hizo la prueba, la meta y cada pasada con sus minutos y sus salidas de los documentos. Después, cada observación con el momento, qué pasó, si obligó a salir de los documentos, su causa, su arreglo y su estado.

No ejecuta nada: es el cuaderno, en datos, de lo que pasó cuando alguien intentó usar el proyecto con solo `README.md` y [`docs/api.md`](../api.md) delante. Lo leen [`registrar_transferencia.py`](registrar_transferencia.md), que lo escribe en Markdown, y [`verificar_transferencia.py`](verificar_transferencia.md), que lo revisa.

## Uso

No se ejecuta solo. Se edita para anotar una pasada nueva o una observación, y después:

```bash
python registrar_transferencia.py --escribir   # deja docs/prueba_transferencia.md al día
python verificar_transferencia.py              # 6 de 6 o dice qué falta
```

## Qué hay dentro

| Constante | Qué es |
| --- | --- |
| `LECTOR` | Quién leyó el proyecto y con qué documentos a la vista |
| `METODO` | Cómo se hizo la prueba, para que nadie lea los minutos como los de un lector nuevo |
| `META` | Llegar a una respuesta en 30 minutos o menos y sin salir de los documentos |
| `CAUSAS` | `documentacion`, `entorno`, `expectativa`, `producto` |
| `ESTADOS` | `resuelta` o `declarada` |
| `PASADAS` | Minutos, salidas de los documentos y si llegó a una respuesta |
| `OBSERVACIONES` | Las seis paradas: T-01 a T-06 |

Las de documentación y entorno llevan `verificacion`: el archivo y la frase exacta que deben aparecer cuando el arreglo esté hecho. Las de producto llevan `ref`, con la limitación `LIM-xx` que las declara.

## Qué se encontró

| ID | Causa | Qué pasó | Estado |
| --- | --- | --- | --- |
| T-01 | documentación | `/salud` devuelve cinco campos y ninguno estaba explicado | resuelta |
| T-02 | documentación | el 503 estaba declarado, sin ejemplo ni condición | resuelta |
| T-03 | documentación | un nombre de documento mal escrito daba un 422 en inglés | resuelta |
| T-04 | entorno | los `curl` con JSON no funcionan en PowerShell | resuelta |
| T-05 | producto | `/consulta` sin clave responde 500, fuera del contrato de errores | declarada (`LIM-01`) |
| T-06 | producto | el catálogo no dice qué preguntas cubre el corpus | declarada (`LIM-02`) |

## Ojo con

- **`preguntas_al_autor` cuenta las salidas de los documentos**, no las preguntas a una persona: en esta prueba no hubo autor a quien preguntar. Si se cambia una observación de `pregunto`, hay que ajustar la pasada o `verificar_transferencia.py` falla en TRA-3.
- **Las frases de `verificacion` se copian del documento, no se recuerdan.** Una mayúscula de diferencia hace que TRA-4 falle.
- **Una observación de producto no se «arregla»**: queda `declarada` con su `LIM-xx`, y la limitación se escribe en la actividad siguiente.
- **Cambiar un dato obliga a regenerar el registro**: la huella del Markdown deja de coincidir y TRA-6 lo dice con las dos huellas.

Atte.-</br>
_Jorge Cárdenas Yañez_
