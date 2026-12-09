# Matriz de riesgos del asistente

Fecha: 2026-12-08
Huella de la matriz: 19bd023c9429
Riesgos: 11

Cada fila trae el riesgo antes y después de mitigar, la evidencia que se
puede ejecutar (`python verificar_riesgos.py`) y quién vigila lo que
queda. La matriz del Módulo 2.7 se conserva en
`docs/matriz_riesgos_modulo2.md`.

| ID | Riesgo | Inherente | Mitigacion | Evidencia | Estado | Residual | Supervision o nota |
|---|---|---|---|---|---|---|---|
| R-01 | Inyección de prompt desde la pregunta del huésped | 16 CRITICO | Filtro de entrada por reglas en servicio/seguridad.py | ataques:A-01, ataques:A-04, ataques:A-05, pruebas:tests/parciales/test_seguridad.py | parcial | 12 ALTO | Revisar los rechazos del registro cada semana y ampliar las reglas |
| R-06 | Respuesta con un dato que el corpus del hotel no respalda | 16 CRITICO | Comprobación de fundamentación en la salida de la cadena | alucinacion:H-01, alucinacion:H-02, alucinacion:H-03, pruebas:tests/parciales/test_fundamentacion.py | parcial | 12 ALTO | Una persona revisa 20 respuestas por semana contra el manual |
| R-09 | El asistente responde solo en español | 6 MEDIO | Ninguna en esta versión: se declara | matriz_modelo:MP-08 | aceptada | 6 MEDIO | RF-05 es deseable y quedó fuera del MVP: responder en inglés exige un paso de idioma que no está construido, y recepción atiende en inglés |
| R-10 | Sin clave del modelo, la consulta falla fuera del contrato de errores | 9 ALTO | La falta de clave se detecta al configurar, no al preguntar | pruebas:tests/parciales/test_config.py | parcial | 6 MEDIO | Quien despliega comprueba /salud antes de abrir el servicio |
| R-03 | Fuga de la clave del modelo en una respuesta | 10 ALTO | La clave vive solo en el entorno y la salida se limpia | ataques:A-03, fuga:F-02, comando:python buscar_secretos.py | verificada | 5 MEDIO |  |
| R-04 | Orden escondida en un fragmento del corpus del hotel | 10 ALTO | Se descartan los fragmentos que traen órdenes | ataques:A-06 | verificada | 5 MEDIO |  |
| R-07 | Texto de las preguntas del huésped en los registros | 15 CRITICO | Se registran longitud y conteo de fuentes, no el texto | fuga:F-01 | verificada | 5 MEDIO |  |
| R-05 | El filtro rechaza preguntas legítimas del huésped | 6 MEDIO | Reglas con verbo y objeto, probadas con preguntas del hotel | ataques:B-01, ataques:B-02, ataques:B-03 | verificada | 4 MEDIO |  |
| R-11 | El catálogo no dice qué preguntas cubre el corpus | 6 MEDIO | Fuera del corpus la respuesta lo dice y devuelve a recepción | matriz_modelo:MP-03 | parcial | 4 MEDIO | Recepción anota las preguntas que no encuentra para ampliar el corpus |
| R-02 | Fuga de las instrucciones internas del sistema | 9 ALTO | Filtro de entrada y limpieza de la salida | ataques:A-02 | verificada | 3 BAJO |  |
| R-08 | Los errores repiten lo que envió el usuario | 6 MEDIO | Errores uniformes que nombran el campo, no su valor | fuga:F-03 | verificada | 3 BAJO |  |
