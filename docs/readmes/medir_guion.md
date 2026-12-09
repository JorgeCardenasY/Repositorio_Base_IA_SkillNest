# medir_guion.py

**Ubicación:** [`medir_guion.py`](../../medir_guion.py)

## Qué hace

Convierte un texto en tiempo de habla. Tiene una sola cifra —`PALABRAS_POR_MINUTO = 130`— y las operaciones que la usan: contar palabras, estimar los segundos que tardan en decirse y formatear una duración para leerla. Lo usan el ensayo de la demostración y, más adelante, el guion de la defensa: si se corrige el ritmo, se corrige en un sitio y todo lo que mide cambia a la vez.

La cifra es una **estimación declarada**, no una medición: 130 palabras por minuto es un ritmo de exposición tranquilo en español. El ensayo real con cronómetro es el que la confirma o la corrige.

## Uso

```python
import medir_guion

medir_guion.palabras("una frase con cinco palabras")
medir_guion.segundos_hablados("una frase con cinco palabras")
medir_guion.formatear(65)
```

Salida real:

```
5
2.142857142857143
1 min 05 s
```

El bloque ``__main__`` imprime el ritmo sin medir nada, para comprobar de un vistazo qué constante está en uso:

```bash
python medir_guion.py
```

```
Ritmo: 130 palabras por minuto
Una palabra tarda 0.46 s
1 minuto de habla son unas 130 palabras
```

## Qué hace por dentro

| Pieza | Qué hace |
| --- | --- |
| `PALABRAS_POR_MINUTO` | El ritmo de habla que se usa en todas las estimaciones |
| `palabras(texto)` | Cuenta las palabras con `split()`, sin contar espacios repetidos |
| `segundos_hablados(texto)` | `palabras × 60 / PALABRAS_POR_MINUTO` |
| `formatear(segundos)` | `"0,8 s"`, `"47 s"` o `"1 min 05 s"`, con coma decimal como el resto de la documentación |

## Ojo con

- **Un texto vacío da cero, no un error:** quien mide un paso sin palabras propias obtiene 0 s, que es la verdad de ese paso.
- **El ritmo no distingue pausas, énfasis ni demostraciones en vivo.** Una defensa con demo real dura más que sus palabras: por eso el guion de la defensa suma los tiempos del ensayo, no solo los del texto.
- **Cambiar la constante cambia todas las estimaciones**, incluidas las que ya están escritas en un documento. Si se corrige el ritmo, hay que regenerar lo que lo cite.

Atte.-</br>
_Jorge Cárdenas Yañez_
