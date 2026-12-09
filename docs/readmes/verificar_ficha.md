# verificar_ficha.py

**Ubicación:** [`verificar_ficha.py`](../../verificar_ficha.py)

## Qué hace

Comprueba la **forma** de las secciones 1 a 3 de la ficha: que existan y se llamen como deben, que no queden marcas `[COMPLETAR]`, que haya al menos 3 RF y 2 RNF con número, que cada RF esté en exactamente un cajón del alcance y que el diagrama citado en la sección 3 exista de verdad en el repositorio. No juzga el contenido.

## Uso

```bash
python verificar_ficha.py
# Ficha verificada: secciones 1 a 3 completas      (código 0)

python verificar_ficha.py
# ERROR: la seccion 2 todavia tiene marcas [COMPLETAR]
# ERROR: la seccion 3 todavia tiene marcas [COMPLETAR]
#
# 2 problema(s) por resolver                       (código 1)
```

## Qué hace por dentro

| Función | Qué hace |
|---|---|
| `normalizar(texto)` | Minúsculas y sin tildes, para comparar encabezados sin depender de cómo se escribieron. |
| `leer_secciones(texto)` | `{número: (encabezado normalizado, cuerpo)}` a partir de `## N. ...`. La reutilizan `ficha_datos.py` y `verificar_ficha_completa.py`. |
| `verificar(texto)` | Devuelve `(errores, avisos)`; los primeros cortan, los segundos solo informan. |
| `main()` | Lee la ficha e imprime `AVISO:` y `ERROR:`; sale con 1 si hay errores. |

## Errores y avisos

- **Error**: falta una sección, quedan marcas, menos RF/RNF de los pedidos, un RNF sin ningún número, un cajón sin línea o un RF sin cajón o en dos, o un diagrama citado que no existe.
- **Aviso**: la sección 1 nombra la solución (`chatbot`, `RAG`, `modelo`, `llm`...). No bloquea, pero es la regla de la lección 01: el problema se escribe con el resultado esperado, no con la tecnología. Este repositorio llegó a tener ese aviso y se corrigió.

## Ojo con

- **El formato es el contrato.** `- RF-01: texto`, `- RNF-01: texto` y las líneas `Imprescindible:`, `Deseable:` y `Fuera de alcance:` sin guiones bajos ni `<br>`. La versión anterior de la ficha usaba `_Imprescindible_:` y el parser no la veía: el alcance parecía vacío sin que nadie lo notara.
- **Las secciones 4 y 5 no se validan aquí**, solo se comprueba que existan: de eso se ocupa `verificar_ficha_completa.py`.
- `MAX_IMPRESCINDIBLES = 5` es orientativo y se aplica como error, porque un MVP con más de cinco imprescindibles es un MVP partido en dos.

Atte.-</br>
_Jorge Cárdenas Yañez_
