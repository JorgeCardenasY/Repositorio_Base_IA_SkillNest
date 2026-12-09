# Prueba de transferencia

Fecha: 2026-12-08
Lector: Recorrido sin contexto sobre un clon limpio de /tmp/transferencia, en Linux, con el README y docs/api.md como unicos documentos a la vista
Meta: llegar a la primera respuesta en 30 minutos o menos y sin salir de los documentos.
Huella del registro: ae5e406a9d11

Método: El autor siguio sus propios documentos desde un clon, sin abrir el codigo. Los minutos son los medidos en la sesion y no representan a una persona que lee por primera vez; lo que se mide es cuantas veces hubo que salir de los documentos (preguntas_al_autor) y cuantas paradas quedaron anotadas. La consulta feliz no se pudo alcanzar sin clave, y eso es la observacion T-05. La pasada 2 se hizo sobre el mismo clon traido al dia con git pull, y lo que comprueba es que cada parada de la primera queda respondida por los documentos: no es la medida de un lector distinto.

## Pasadas

| Pasada | Minutos | Preguntas al autor | Resultado |
|--------|---------|--------------------|-----------|
| 1 | 1 | 1 | no cumple |
| 2 | 1 | 0 | cumple |

## Observaciones

| ID | Pasada | Momento | Que paso | Causa | Arreglo | Estado |
|----|--------|---------|----------|-------|---------|--------|
| T-01 | 1 | comprobar el servicio | /salud respondio estado ok con modelo sin clave, modelo_activo simulado y motivo en nulo. Ni la referencia ni el README explican que significa cada campo ni por que motivo viene vacio. | documentacion | Una tabla con el significado de cada campo de /salud, escrita junto a los ejemplos porque el contrato no la trae. | resuelta |
| T-02 | 1 | probar un error | La referencia declara un 503 para /salud y no lo ilustra ni dice con que variables se produce. La condicion estaba en la tabla de configuracion del README, en otra seccion. | documentacion | El ejemplo E-08 ejecuta la aplicacion con MODELO_ACTIVO=real y sin GEMINI_API_KEY, y la frase que acompana al ejemplo dice como se reproduce. | resuelta |
| T-03 | 1 | pedir un documento | Pedi /documentos/horarios.md, sin las dos cifras que pide el patron, y recibi un 422 con un mensaje en ingles. Los nombres que existen solo se ven ejecutando /documentos. | documentacion | Tabla de documentos que existen, con nombre, titulo y seccion, sacada del catalogo del servicio y no de una lista escrita aparte. | resuelta |
| T-04 | 1 | repetir los comandos en otro equipo | Los curl de la referencia llevan el cuerpo JSON entre comillas simples. En Windows PowerShell curl es otra orden y el cuerpo llega sin las comillas dobles. No se midio en esta pasada, que fue en Linux: es previsible para quien lea desde Windows. | entorno | Una linea de Python equivalente, sin comillas simples, junto a cada curl, y una nota que nombra PowerShell. | resuelta |
| T-05 | 1 | hacer una pregunta | POST /consulta con una pregunta normal respondio 500 Internal Server Error en texto plano, y no con el formato de codigo y mensaje que usan los demas errores. | producto | Se declara como limitacion: sin clave no hay consulta, y hoy ese fallo no cumple el contrato de errores. | declarada |
| T-06 | 1 | hacer una pregunta propia | Pregunte por el traslado al aeropuerto y no habia forma de saber si el corpus lo cubre: el catalogo trae titulo y seccion, no de que habla cada documento, asi que tuve que abrir datos/corpus_hotel para comprobar que ninguno lo menciona. | producto | Se declara como limitacion: el catalogo no dice que preguntas cubre el corpus. | declarada |
