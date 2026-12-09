# medir_guion.py

**Ubicación:** [`medir_guion.py`](../../medir_guion.py)

## Qué hace

Convierte un texto en tiempo de habla y comprueba el guion de la defensa contra la realidad del repositorio. Tiene una sola cifra —`PALABRAS_POR_MINUTO = 130`— y nueve comprobaciones sobre `docs/defensa.md`: que las cinco partes estén en orden y sumen ocho minutos, que cada una quepa en su tope, que la sección de la demo cite los mismos siete pasos y títulos que `ensayo_demo.PASOS`, que las cifras del guion coincidan con el `README.md` y los verificadores, y que cada ruta citada exista.

La cifra es una **estimación declarada**, no una medición: 130 palabras por minuto es un ritmo de exposición tranquilo en español. El ensayo con cronómetro es el que la confirma o la corrige.

## Uso

```bash
python medir_guion.py
```

Salida real:

```
parte  palabras   tope   hablado  título
    1       128    130      1.0 m  Problema
    2       211    260      1.6 m  Arquitectura
    3       192    260      1.5 m  Riesgos y límites
    4       148    260      1.1 m  Demo
    5       106    130      0.8 m  Cierre

PASA  GUION-1 cinco partes en orden -> partes [1, 2, 3, 4, 5]
PASA  GUION-2 los minutos suman ocho -> suman 8 min
PASA  GUION-3 cada parte cabe en su tiempo -> todas por debajo de su tope
PASA  GUION-4 ninguna parte está vacía -> las cinco tienen texto
PASA  GUION-5 la demo cita los siete pasos -> cita 7 de 7
PASA  GUION-6 la demo coincide con ensayo_demo.PASOS -> mismos pasos y títulos
PASA  GUION-7 las cifras coinciden con el repositorio -> 6 cifras comprobadas
PASA  GUION-8 las rutas citadas existen -> 6 rutas
PASA  GUION-9 el total hablado cabe en ocho minutos -> 6.1 min hablados de 8

9 de 9 comprobaciones cumplidas
```

Como biblioteca:

```python
import medir_guion

medir_guion.palabras("una frase con cinco palabras")
medir_guion.hablado("una frase con cinco palabras")
medir_guion.formatear(65)
```

```
5
0.038461538461538464
1 min 05 s
```

## Qué hace por dentro

| Pieza | Qué hace |
| --- | --- |
| `PALABRAS_POR_MINUTO` y `MINUTOS_TOTALES` | El ritmo de habla (130) y el tope de la defensa (8) |
| `palabras()`, `segundos_hablados()`, `hablado()` y `formatear()` | Cuentan y convierten; `formatear` usa coma decimal como el resto de la documentación |
| `secciones_del_guion(texto)` | Lee los encabezados `## N. Título (M min)` y devuelve número, título, tope y cuerpo de cada parte |
| `cuerpo_de(partes, numero)` | El cuerpo de una parte, o cadena vacía si no está |
| `cifras_reales()` | Lee endpoints de `servicio/main.py`, documentos del corpus, chunks del `README`, verificadores de `verificar_todo` y pasos de `ensayo_demo` |
| `comprobar(texto=None)` | Las nueve comprobaciones como `(nombre, bool, detalle)`; acepta un guion distinto para probarlas |

## Ojo con

- **El guion no tiene que llenar los ocho minutos, solo no pasarse.** La corrida real habla 6,1 minutos: el margen es para la demo en vivo, que no se lee.
- **`GUION-6` compara títulos exactos**, no aproximados: si `ensayo_demo.py` cambia el nombre de un paso, el guion deja de cumplir hasta que se actualice. Es la misma regla que hace útil el ensayo.
- **Las cifras se leen de donde viven, no se copian aquí:** pruebas y fichas del `README.md`, verificadores de `verificar_todo.VERIFICADORES`, pasos de `ensayo_demo.PASOS`. Si una fuente cambia de forma, la comprobación lo dice en vez de aprobar en vacío.
- **Las cifras que no se comprueban pueden quedar viejas:** la latencia (5,4 s) y el coste por consulta salen de `registros_latencia_costo.jsonl` y se citan como una corrida con fecha, no como una promesa.
- **Cambiar la constante cambia todas las estimaciones**, incluidas las escritas en documentos. Si se corrige el ritmo, hay que regenerar lo que lo cite.

Atte.-</br>
_Jorge Cárdenas Yañez_
