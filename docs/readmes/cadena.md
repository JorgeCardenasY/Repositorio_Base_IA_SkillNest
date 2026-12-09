# cadena.py (src)

**Ubicación:** [`src/cadena.py`](../../src/cadena.py)

## Qué hace

La primera cadena del Módulo 2: una plantilla con dos variables (`tema` y `area`), un modelo de Gemini y un `StrOutputParser` que devuelve texto. Sirve para ver que una cadena de LangChain es un objeto componible con `|`, y que `PromptTemplate` convierte un texto con llaves en una plantilla con nombre de variables.

También deja preparada, sin ejecutarla, la versión con rol: `plantilla_conrol` es un `ChatPromptTemplate` con un mensaje de sistema y uno humano. Es la diferencia entre pedir «explica esto» y pedir «eres un experto y respondes con texto simple».

## Uso

```bash
python src/cadena.py
```

Salida real (recortada), con la clave del `.env` y una llamada al modelo:

```
La **Chilenización de Arica** fue un proceso político, social y cultural impulsado por el
Estado chileno entre fines del siglo XIX y principios del siglo XX (tras la Guerra del
Pacífico), cuyo objetivo era asimilar a la población local y consolidar la soberanía
chilena… un hito fundamental para quienes trabajan en **Casa Copaja**, ya que este
espacio patrimonial es precisamente un testigo vivo de esa época de transición.
```

## Qué hace por dentro

| Pieza | Qué hace |
| --- | --- |
| `modelo` | `ChatGoogleGenerativeAI(model="gemini-3.6-flash")`; la clave la toma del entorno |
| `plantilla` | La plantilla de dos variables, `{tema}` y `{area}` |
| `cadena_simple` | `plantilla \| modelo \| StrOutputParser()` |
| `plantilla_conrol` | La misma pregunta con un mensaje de sistema que fija el rol y el registro |

## Ojo con

- **El archivo consulta al modelo y hace `print` al importarse.** La llamada y el `print` están en el cuerpo del módulo, no bajo `if __name__ == "__main__"`, así que un `import cadena` gasta cuota y escribe en la salida. Es el estilo de los primeros ejercicios del módulo; el servicio no lo usa y por eso no se corrigió aquí. Si se importa, hay que saberlo.
- **La salida no es reproducible:** es texto de un modelo, no un cálculo. La ficha guarda una corrida real con su fecha, no una promesa de que diga lo mismo mañana.
- **`plantilla_conrol` se define pero no se usa:** queda como el paso siguiente del ejercicio, y por eso la ficha lo dice en vez de presentarlo como parte de la cadena que corre.

Atte.-</br>
_Jorge Cárdenas Yañez_
