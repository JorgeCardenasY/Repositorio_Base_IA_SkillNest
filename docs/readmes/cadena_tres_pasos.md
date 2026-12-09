# cadena_tres_pasos.py

**Ubicación:** [`src/cadena_tres_pasos.py`](../../src/cadena_tres_pasos.py)

## Qué hace

Encadena tres transformaciones sobre un texto: extrae sus tres puntos clave, los reescribe en lenguaje simple y los formatea como lista de viñetas. Cada paso es una plantilla con su propio `PromptTemplate`, y el pegamento son dos `lambda` que le dan al paso siguiente la clave que espera (`{"puntos": ...}` y `{"texto_simple": ...}`).

Es el patrón de cadena multi-paso: el resultado de un paso no se imprime, se convierte en la entrada del siguiente. La cadena se lee de arriba abajo como el texto que se le manda al modelo en cada etapa.

## Uso

```bash
python src/cadena_tres_pasos.py
```

Salida real (recortada), tres llamadas al modelo:

```
* **División:** La IA fragmenta el texto en piezas pequeñas (palabras, partes de palabras o signos).
* **Procesamiento:** Desarma tu mensaje en esos fragmentos para poder interpretarlo.
* **Generación:** Responde uniendo pieza por pieza, adivinando cuál es la más lógica a continuación.
```

## Qué hace por dentro

| Pieza | Qué hace |
| --- | --- |
| `paso_extraccion` | «Devuelve solo sus 3 puntos clave, uno por línea, sin desarrollarlos» |
| `paso_simplificacion` | «Reescribe estos puntos en lenguaje simple, sin jerga técnica» |
| `paso_formato` | «Convierte este texto en una lista de viñetas markdown de máximo 3 líneas» |
| `cadena_tres_pasos` | La composición: tres plantillas, tres llamadas al modelo y dos `lambda` que renombran la salida para la siguiente entrada |

## Ojo con

- **Cada invocación son tres llamadas al modelo**, no una: el coste y la latencia se triplican respecto de pedir lo mismo en un solo prompt. La ventaja es que cada paso se puede evaluar por separado.
- **El archivo consulta al modelo y hace `print` al importarse**, igual que `src/cadena.py`: la invocación está en el cuerpo del módulo. Importarlo gasta cuota.
- **Las `lambda` son el contrato entre pasos.** Si un paso devolviera una lista en vez de texto, la plantilla siguiente recibiría una representación y el resultado sería basura sin error visible; aquí se confía en `StrOutputParser`.
- **`texto_prueba` es el texto de la lección**, no un dato del hotel: la ficha lo aclara para que no se confunda con el corpus del asistente.

Atte.-</br>
_Jorge Cárdenas Yañez_
