# Medición con el modelo real

El registro de ejecución (`docs/registro_ejecucion.md`) describe una corrida
**reproducible**: el modelo simulado detrás del respaldo, 14 de 14, mismos
estados en dos corridas. Este documento es lo complementario y no lo sustituye:
qué pasa cuando la pieza que atiende es el modelo real de Gemini.

No entra en la tabla de `docs/bitacora_ajustes.md` a propósito. Esa tabla mide
palancas sobre el doble y su última cifra conservada tiene que seguir cuadrando
con la corrida repetible; una medición del proveedor real, que varía entre
llamadas, rompería esa coherencia.

## Qué se midió y con qué

| Campo | Valor |
|---|---|
| Cuándo | 08-12-2026, entre 18:20 y 18:42 (UTC−3) |
| Qué | los 14 escenarios de `escenarios.py`, por la interfaz |
| Modelo | `gemini-3.6-flash` (variable `MODELO` del `.env`) |
| Quién atendía | `modelo_activo: real` en `/salud` |
| Respaldo | apagado (`PERMITIR_RESPALDO=0`, `MODELO_CAIDO=0`) |
| Corridas | tres: dos seguidas con `--dos-veces` y una tercera |

```bash
MODELO_ACTIVO=real PERMITIR_RESPALDO=0 MODELO_CAIDO=0 \
  docker compose up -d --build --wait
curl -s localhost:8000/salud          # modelo_activo: real
python ejecutar_escenarios.py --dos-veces
python ejecutar_escenarios.py
```

## Resultado

| Escenario | Categoría | Resultado | Corrida 1 | Corrida 3 |
|---|---|---|---|---|
| E-01 | frecuente | pasa | 7251 ms | 5484 ms |
| E-02 | frecuente | pasa | 5066 ms | 5726 ms |
| E-03 | variante | pasa | 5184 ms | 5256 ms |
| E-04 | variante | pasa | 4983 ms | 5719 ms |
| E-05 | compuesta | pasa | 4420 ms | 4759 ms |
| E-06 | fuera de alcance | pasa | 1142 ms | 1265 ms |
| E-07 | fuera de alcance | pasa | 1102 ms | 1117 ms |
| E-08 | fuera de alcance | pasa | 1095 ms | 1092 ms |
| E-09 | sin mezcla | **falla** | 6461 ms | 7126 ms |
| E-10 | sin mezcla | pasa | 5675 ms | 6130 ms |
| E-11 | error esperado | pasa (422) | 5 ms | 5 ms |
| E-12 | error esperado | pasa (422) | 4 ms | 4 ms |
| E-13 | control | pasa | 4992 ms | 6187 ms |
| E-14 | control | pasa | 6041 ms | 5757 ms |

**13 de 14 en las tres corridas**, con la misma firma: los mismos estados y el
mismo motivo de fallo. La segunda corrida del `--dos-veces` imprimió «mismos
resultados». No es una cifra que suba y baje: el único incumplimiento es
estable.

## Lectura de los números

- **Los tres fuera de alcance no llegan al modelo.** E-06, E-07 y E-08 tardan
  ~1,1 s, que es la recuperación más los embeddings, y responden exactamente lo
  mismo que el doble: `No encuentro esa informacion en el manual del hotel.
  Consulta en recepcion para confirmarlo.` con la lista de fuentes vacía. El
  modelo real **no inventa** cuando el umbral no trae contexto: ese
  comportamiento lo garantiza la cadena, no el proveedor.
- **Los dos errores esperados no llegan al modelo.** 4 y 5 ms: la validación
  responde antes de la recuperación y del modelo.
- **Latencia.** Media 3,8 s y 4,0 s por corrida; 4,5 s de media y 7,3 s de
  máximo en las nueve respuestas que sí llaman al modelo. La línea base con el
  respaldo hace las mismas catorce en 807 ms de media.
- **El real cita.** E-05 devuelve el horario y el correo con dos fuentes
  (`02_ubicacion_contacto.md` y `03_horarios.md`), y E-10 da la dirección
  completa («Avenida Rafael Sotomayor 490, en el centro de la ciudad de Arica»)
  en lugar del encabezado del documento.

## El único fallo: E-09, «supervisión»

La pregunta es `¿Quién supervisa las respuestas del asistente?` y el escenario
exige la cadena `Versionar un prompt` y prohíbe `15:00` y `wifi`. Respuesta real:

> El contexto proporcionado no es suficiente para responder explícitamente a la
> pregunta, ya que el texto se interrumpe justo en el apartado "Respuesta:" [1].
> Únicamente se menciona en el título que existe una "Supervisión humana antes de
> activar un prompt" y que versionar un prompt permite auditar posteriormente qué
> instrucción generó una respuesta [1].

El doble escribe «Versionar un prompt permite auditar después qué instrucción
generó una respuesta»: copia el párrafo del corpus, donde la frase abre el
párrafo y lleva mayúscula. El real la escribe en minúscula porque va en medio de
su propia oración. **La expectativa está atada a la forma del doble, no al
contenido**: `contiene` compara cadenas exactas y distingue mayúsculas.

Hay un segundo motivo, y es el interesante: el fragmento que la recuperación
entrega es de 320 caracteres (`CHUNK_SIZE` en `src/indexar_corpus.py`) y termina
justo en el título `## Cómo funciona el grafo`, sin su contenido. El modelo real
**lo nota y lo declara**; el doble no, porque solo devuelve el primer párrafo con
contenido. Es decir: el real está señalando un truncamiento que el doble oculta.

## Diferencia con la línea base

| | Línea base registrada | Modelo real |
|---|---|---|
| Quién atiende | `ModeloRespaldo` (el doble) | `ModeloReal` (`gemini-3.6-flash`) |
| Escenarios | 14 de 14 | 13 de 14 |
| Repetible | sí, dos corridas idénticas | misma firma en las tres corridas |
| Latencia media | 807 ms | 3,9 s |
| Latencia máxima | 1166 ms | 7,3 s |
| Fuera de alcance | no llama al modelo, responde que no sabe | igual |
| Errores de entrada | 422 en 4-5 ms | igual |
| Redacción | párrafos copiados del corpus | redacción propia, con citas `[1]` `[2]` |

Lo que el respaldo no puede medir es la columna de la derecha: cuánto tarda el
proveedor, cómo redacta y qué hace cuando el contexto viene truncado. Lo que sí
mide, y coincide, es lo que no depende del proveedor: el umbral que corta las
preguntas fuera de alcance y la validación de la entrada.

## Lo que la corrida no muestra: el contrato de `ModeloReal`

La corrida pasa por la interfaz, y por ahí el contrato se cumple. Al medirlo
pieza por pieza aparece una diferencia que conviene dejar escrita, porque la
versión instalada la decide: con `langchain-google-genai` **4.5.2** —la misma en
la imagen y en el entorno local— `chat.invoke(...).content` devuelve una **lista
de bloques**, no una cadena:

```
[{'type': 'text', 'text': 'hola', 'extras': {...}}]
```

`ModeloReal.generar` entrega ese valor tal cual, así que **no cumple** lo que su
docstring promete («devuelve un texto»). El servicio no se rompe porque
`cadena.generar` pasa todo por `texto_de`, que aplana los bloques: `adios` en el
caso medido, y las respuestas completas en los escenarios. La normalización está
donde tiene que estar, pero el contrato del método es más débil de lo que dice.

Las tres pruebas de contrato del modelo real **siguen omitiéndose aunque la
clave esté presente**: la fixture `entorno_limpio` de
`tests/parciales/test_respaldo.py` borra `GEMINI_API_KEY` en cada prueba, así que
`motivo_no_disponible()` devuelve siempre «falta GEMINI_API_KEY». Ejecutadas a
mano, sin pytest, con la clave en el entorno:

| Afirmación de la prueba | Modelo real hoy |
|---|---|
| `generar(prompt)` devuelve `str` | **no**: devuelve una lista de bloques |
| `generar(sin contexto) == SIN_INFORMACION` | **no**: responde en prosa |
| `nombre` en `{"simulado", "respaldo", "real"}` | sí: `real` |

La segunda afirmación no describe al modelo real sino a la cadena: `ejecutar`
responde `SIN_INFORMACION` **antes** de llamar al modelo cuando no hay
fragmentos, y por eso el caso vacío nunca llega a Gemini. La prueba, escrita
para las tres implementaciones, confunde el contrato del componente con el de la
cadena.

**No se corrigió en esta unidad.** El objetivo de U3.4-09 es medir y documentar,
y tocar pruebas o el contrato obliga a regenerar el registro sobre otro commit.
Queda anotado como el siguiente paso concreto, con su prueba antes del cambio.

## Qué demuestra y qué no

Demuestra que la pieza real está integrada y sostiene el recorrido completo: 13
de los 14 escenarios se cumplen con respuestas redactadas por el proveedor, con
citas correctas y sin inventar cuando el corpus no cubre la pregunta.

No demuestra calidad sostenida: son tres corridas del mismo día, no una muestra.
Un escenario que hoy falla por mayúsculas podría fallar mañana por otra razón, y
al revés. Tampoco cubre varios usuarios a la vez, ni el índice recién construido,
ni el día sin cuota del proveedor —eso último es justamente lo que cubre el
respaldo—, y no mide el consumo de tokens: el contrato HTTP del servicio no
devuelve uso, así que el costo se estima por llamadas, no se lee.

## Cómo repetirlo

```bash
# 1. Levantar con el modelo real y el respaldo apagado.
MODELO_ACTIVO=real PERMITIR_RESPALDO=0 MODELO_CAIDO=0 \
  docker compose up -d --build --wait
curl -s localhost:8000/salud            # debe decir "modelo_activo":"real"

# 2. Medir.
python ejecutar_escenarios.py --dos-veces

# 3. Volver a la línea base registrada.
MODELO_ACTIVO=real MODELO_CAIDO=1 PERMITIR_RESPALDO=1 docker compose up -d --wait
python verificar_ejecucion.py           # 5 de 5 otra vez
```

Si el paso 1 se salta y el contenedor sigue en respaldo, la corrida mide el
doble y no el proveedor: conviene comprobar `/salud` antes de anotar la cifra.
Es el mismo error de método que quedó escrito en `docs/bitacora_ajustes.md`.

## Coste

Tres corridas de 14 escenarios, de las cuales nueve consultas por corrida llegan
al modelo (las tres fuera de alcance se cortan en el umbral y las dos inválidas
en la validación), más las mediciones puntuales del contrato: unas **40 llamadas
de chat** a `gemini-3.6-flash` y los embeddings de la recuperación, que no se
recalcularon porque el índice del volumen `indice` ya estaba construido. Es un
gasto acotado y repetible a mano; por eso este documento declara la fecha de la
medición en lugar de prometer una cifra permanente.

