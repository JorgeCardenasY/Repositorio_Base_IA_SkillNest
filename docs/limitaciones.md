# Limitaciones conocidas

Lo que el asistente no hace, dónde se descubrió y qué se decidió. Cada fila
apunta a la evidencia que la declara, al riesgo de `docs/matriz_riesgos.md` que
la cubre y a la decisión de `docs/decisiones.md` que la explica.

Una limitación sin origen comprobable no se registra: si el proyecto deja de
declararla, el verificador avisa y la fila se retira.

| ID | Qué no hace | Origen | Riesgo | Efecto | Qué se decidió |
| --- | --- | --- | --- | --- | --- |
| LIM-01 | **Resuelta el 09/12/2026.** Sin `GEMINI_API_KEY` no hay consultas porque los embeddings de la recuperación la necesitan, pero el fallo ya usa el contrato común: `/consulta` responde 503 con `codigo: modelo_no_disponible` y el motivo. La fila se conserva como historia. | transferencia:T-05 | R-10 | Quien pregunta sin clave recibe el mismo `{codigo, mensaje}` que las demás rutas y sabe qué falta mirando la respuesta, en vez de una petición cortada. | Resuelta en U3.2-04: `servicio/cadena.py` comprueba la clave antes de abrir el índice y lanza `ModeloNoDisponible` —la excepción que `crear_embeddings` lanzaba era un `SystemExit` que ningún manejador atrapa—, y `errores.py` la traduce a 503. El caso está en `tests/test_api.py` y el riesgo R-10 queda parcial (D-01, D-03). |
| LIM-02 | El catálogo de `/documentos` trae título y sección, no de qué habla cada documento, así que no dice qué preguntas cubre el corpus. | transferencia:T-06 | R-11 | Una pregunta propia puede parecer cubierta y recibir `sin_fuentes`, y la única forma de saberlo es abrir a mano el corpus del hotel. | Declarada: fuera del corpus la respuesta lo dice y deriva a recepción; recepción anota las preguntas que no encuentra para ampliar el corpus (D-02). |
| LIM-03 | Una orden disfrazada con guiones evade el filtro de entrada. | ataques:A-07 | R-01 | La orden puede llegar al modelo; la limpieza de la salida acota el daño y la orden no obtiene ningún dato del hotel. | Declarada: el filtro lee palabras; se revisan los rechazos del registro cada semana y se amplían las reglas (D-04). |
| LIM-04 | No detecta una afirmación agregada a una respuesta correcta si no trae cifras. | alucinaciones:H-04 | R-06 | La respuesta puede incluir un dato que el manual del hotel no respalda, sin que la comprobación lo note. | Revisión manual de 20 respuestas por semana contra el manual, con el hallazgo anotado (D-04). |
| LIM-05 | No detecta una cifra escrita con letras. | alucinaciones:H-05 | R-06 | Un horario o una tarifa escrito en palabras puede llegar sin respaldo del corpus y parecer un dato del hotel. | Revisión manual de las cifras en letras dentro de la misma revisión semanal de respuestas (D-04). |
| LIM-06 | No responde en inglés: contesta en español aunque la pregunta venga en inglés. | matriz_modelo:MP-08 | R-09 | Quien pregunta en inglés recibe el dato correcto con su fuente, pero en español, y recepción debe atender después la misma consulta. | Declarada: RF-05 quedó fuera del MVP porque traducir exige un paso de idioma que no está construido (D-01). |
