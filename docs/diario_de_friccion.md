# Diario de fricción del caso modelo

Proyecto seguido: `/tmp/caso_ajeno`, un clon de este repositorio con el README de seis líneas de la lección, guardado en git con el mensaje «README minimo». Lo recorrí sin usar nada que no estuviera en ese README o a la vista en la carpeta: sin clave de Gemini, sin Docker para el servicio y con un entorno virtual recién creado. No corregí nada mientras anotaba; la reparación es la actividad U3.6-03 y este diario es su insumo.

Los comandos del caso modelo de la lección hablan de `/consultas` y de `/envios/PED-0000`. Este servicio expone `/consulta` y `/documentos/{nombre}`, así que las pruebas se hicieron contra esas rutas.

| Nº | Qué pasó | Qué faltaba | Sección |
|----|----------|-------------|---------|
| 1 | La raíz tiene 57 entradas y ninguna guía: no sé qué son `datos/`, `imgs/`, `prompts/`, `src/` ni cuáles scripts hay que usar primero. | Qué hay en cada carpeta y qué script importa. | Estructura |
| 2 | El README solo decía «docker compose up». No supe si necesitaba Docker, qué versión de Python usar ni que `vectorstore/` no viaja en el clon. | Lo que hay que tener antes de empezar. | Requisitos |
| 3 | Con un entorno virtual nuevo e `pip install -r requirements.txt`, `python -m pytest -q` respondió «No module named pytest». | Los pasos de instalación completos. | Instalación |
| 4 | Instalé pytest a mano y acerté de casualidad. Hay `requirements.txt` y `requirements-dev.txt` y nada dice cuál corresponde: el de desarrollo es el que trae pytest, httpx2 y cowsay. | Qué archivo instalar y para qué sirve cada uno. | Instalación |
| 5 | Sin Docker no supe cómo arrancar. Lo encontré leyendo la última línea del `Dockerfile`: el comando con uvicorn, `servicio.main:app` y el puerto 8000. | El comando de arranque sin contenedor y su puerto. | Cómo arrancar |
| 6 | `/salud` respondió `modelo: sin clave` y `modelo_activo: simulado`. No supe si era un error o el estado normal de un servicio sano. | Qué debe verse cuando todo va bien. | Cómo comprobar |
| 7 | El fichero `.env.example` solo aparece al mirar los ocultos y ninguna variable estaba explicada: no sabía cuál es secreta, cuál es obligatoria ni qué valor toman por omisión. | Cada variable, si es secreto y su valor por omisión. | Configuración |
| 8 | No supe qué enviar a `/consulta`: mandé `question` y el error nombró `pregunta`; sin la cabecera `Content-Type` el mensaje habla de un «cuerpo» inválido y engaña. | Las operaciones, el cuerpo de cada una y un ejemplo que se pueda copiar. | El servicio HTTP |
| 9 | Probé `/consultas` y `/envios/1001` y dieron 404. `/documentos/1001` dio 422 y solo el mensaje reveló el patrón del nombre: dos cifras, guion bajo, palabras en minúscula y extensión `.md`. | El formato de los identificadores que acepta el servicio. | El servicio HTTP |
| 10 | Una pregunta normal por `/consulta` devolvió 500 «Internal Server Error». El motivo, «Falta GEMINI_API_KEY», solo aparecía en el log del servidor, no en la respuesta. | Qué hacer cuando el servicio responde 500 y qué variable falta. | Problemas frecuentes |
| 11 | Con el puerto 8000 ocupado por otro programa, uvicorn imprimió «Application startup complete» y justo después «address already in use». | Qué pasa si el puerto está ocupado y cómo cambiarlo. | Problemas frecuentes |
| 12 | Sin clave no pude comprobar ninguna respuesta y nada dice qué es lo que el proyecto sabe que no hace bien: una respuesta rara podía ser un error o una limitación declarada. | Lo que se sabe que no funciona y por qué se decidió dejarlo así. | Limitaciones |
| 13 | `/salud` dice «simulado» y las respuestas se arman con trozos del corpus. Nada explica por qué no hay un modelo real, qué proveedor se usa ni qué cuesta cada consulta. | Por qué se eligió así y qué implica en costo y alcance. | Decisiones |

## Qué se aprende de la tabla

Cada fila nombra una sección que el README de este repositorio ya tiene: el diario no pide nada nuevo, solo pide lo que el texto del caso modelo no dice. Dos secciones acumulan dos fricciones, `Instalación` y `El servicio HTTP`, y `Problemas frecuentes` otras dos: son las tres donde un lector nuevo se detiene más de una vez.

La columna «qué faltaba» está escrita desde el lado del lector, no del autor. «Arreglar el README» no es una necesidad del lector; «qué archivo instalar» sí.

Y una fricción que no se descubre ejecutando: la 13. El servicio funciona, responde y aun así deja la duda de si lo que se ve es lo que se quiso construir. Esa se responde con la sección de decisiones, no con un comando.

## Ida y vuelta

Con el diario escrito, el mismo script sirve para los dos lados: contra el README del caso modelo nombra las diez secciones que faltan y termina con código 1; contra el README de este repositorio, que se completó en U3.6-03, dice que están las diez:

```
$ python contar_friccion.py
El servicio HTTP      2
Instalación           2
Problemas frecuentes  2
Configuración         1
Cómo arrancar         1
Cómo comprobar        1
Decisiones            1
Estructura            1
Limitaciones          1
Requisitos            1

13 fricciones en 10 secciones
```

```
$ python contar_friccion.py --readme /tmp/caso_ajeno/README.md
[... las mismas diez líneas ...]
FALTA la seccion Estructura
FALTA la seccion Requisitos
FALTA la seccion Instalación
FALTA la seccion Cómo arrancar
FALTA la seccion Cómo comprobar
FALTA la seccion Configuración
FALTA la seccion El servicio HTTP
FALTA la seccion Problemas frecuentes
FALTA la seccion Limitaciones
FALTA la seccion Decisiones
$ echo $?
1
```

```
$ python contar_friccion.py --readme README.md
[... las mismas diez líneas ...]
README.md tiene las 10 secciones del diario
$ echo $?
0
```

La suma de las cuentas es 13, que es el número de filas escritas: ninguna fila se perdió por una tubería de más.
