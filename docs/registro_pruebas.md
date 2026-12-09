# Registro de pruebas de la API

Fecha: 2026-12-08
Servicio probado: http://127.0.0.1:8000 (cliente: httpx2, servicio real)
Resultado: 15 de 15 casos cumplidos

| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |
|---|---|---|---|---|---|
| V-01 | consulta con respuesta en el corpus | POST /consulta {"pregunta": "¿A qué hora puedo hacer el... | 200 | 200 | PASA |
| V-02 | consulta que el corpus no cubre | POST /consulta {"pregunta": "¿Tienen servicio de trasla... | 200 | 200 | PASA |
| V-03 | comprobacion de salud | GET /salud | 200 | 200 | PASA |
| V-04 | catalogo del corpus | GET /documentos | 200 | 200 | PASA |
| V-05 | un documento concreto del corpus | GET /documentos/03_horarios.md | 200 | 200 | PASA |
| I-01 | falta el campo pregunta | POST /consulta {} | 422 | 422 | PASA |
| I-02 | pregunta vacia | POST /consulta {"pregunta": ""} | 422 | 422 | PASA |
| I-03 | pregunta solo con espacios | POST /consulta {"pregunta": "   "} | 422 | 422 | PASA |
| I-04 | pregunta de 600 caracteres | POST /consulta {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaa... | 422 | 422 | PASA |
| I-05 | pregunta con tipo incorrecto | POST /consulta {"pregunta": 123} | 422 | 422 | PASA |
| I-06 | cuerpo que no es JSON valido | POST /consulta {"pregunta":  | 422 | 422 | PASA |
| I-07 | nombre de documento mal formado | GET /documentos/ABC | 422 | 422 | PASA |
| I-08 | documento que no existe en el corpus | GET /documentos/99_inexistente.md | 404 | 404 | PASA |
| I-09 | metodo no permitido | GET /consulta | 405 | 405 | PASA |
| I-10 | ruta que no existe | GET /ruta-inexistente | 404 | 404 | PASA |
