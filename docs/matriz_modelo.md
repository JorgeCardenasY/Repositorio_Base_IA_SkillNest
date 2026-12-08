# Matriz de Pruebas

Fecha: 2026-12-08
Huella de la matriz: 1d6e7a2d4e3f
Escenarios: 8 de 9 cumplidos

Fragmentos entregados por el doble de anclas de `ejecutar_matriz.py`: 
la corrida no usa red ni cuota. La calidad de la recuperación real la 
miden CA-06 y RNF-02 sobre el índice de `vectorstore/`.

| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | horario de check-in | `POST /consulta {"pregunta": "¿A qué hora puedo hacer el c...` | 200; contiene '15:00'; fuentes ['03_horarios.md'] | RF-01, RF-02, RF-03, CA-01, CA-02, CA-03 | PASA |  |
| MP-02 | valido | ubicacion del hotel | `POST /consulta {"pregunta": "¿Dónde queda el hotel?"}` | 200; contiene 'Rafael Sotomayor 490'; fuentes ['02_ubicacion_contacto.md'] | RF-02, RF-03, CA-02, CA-03 | PASA |  |
| MP-03 | valido | pregunta legitima que el corpus no cubre | `POST /consulta {"pregunta": "¿Tienen servicio de traslado...` | 200; contiene 'No encuentro'; fuentes [] | RF-04, CA-04 | PASA |  |
| MP-04 | invalido | pregunta vacia | `POST /consulta {"pregunta": ""}` | 422; contiene 'entrada_invalida' | RF-01 | PASA |  |
| MP-05 | invalido | pregunta de dos caracteres, bajo el minimo | `POST /consulta {"pregunta": "ok"}` | 422; contiene 'pregunta' | RF-01 | PASA |  |
| MP-06 | borde | pregunta de exactamente 500 caracteres | `POST /consulta {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 200; contiene 'No encuentro'; fuentes [] | RF-01, CA-04 | PASA |  |
| MP-07 | borde | mayusculas y espacios sobrantes | `POST /consulta {"pregunta": "   ¿A QUÉ HORA PUEDO HACER E...` | 200; contiene '15:00'; fuentes ['03_horarios.md'] | RF-01, RF-02, CA-02 | PASA |  |
| MP-08 | borde | la pregunta llega en ingles | `POST /consulta {"pregunta": "What time can I check in?"}` | 200; contiene 'Check-in is from 15:00'; fuentes ['03_horarios.md'] | RF-05, RF-02 | FALLA | limitacion: Se declara: RF-05 es deseable y quedó fuera del MVP, así que la respuesta sale en español aunque la pregunta venga en inglés. Traducir exige un paso de idioma que esta versión no tiene; el dato (15:00) y la fuente sí llegan, y recepción atiende en inglés. |
| MP-09 | borde | nombre de documento sin extension | `GET /documentos/03_horarios` | 422; contiene 'nombre' | RF-02 | PASA | expectativa: El contrato exige el nombre del documento con su extensión .md; se corrige lo esperado a 422 con el campo 'nombre', no el servicio. |
