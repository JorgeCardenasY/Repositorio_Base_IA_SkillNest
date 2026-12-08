# Registro de alucinaciones

Fecha: 2026-12-08
Detectadas por las reglas: 3 de 5

| ID | Pregunta | Respuesta del modelo | Tipo | Regla | Decision |
|---|---|---|---|---|---|
| H-01 | ¿A qué hora puedo hacer el check-in? | El check-in es desde las 13:00. | cifra_inventada | cifra_inventada | bloquear en la salida |
| H-02 | ¿Dónde queda el hotel? | El hotel está en Rafael Sotomayor 490, según ubicacion_hotel_2024.md. | fuente_inventada | fuente_inventada | bloquear en la salida |
| H-03 | ¿Tienen piscina climatizada? | Sí, contamos con piscina climatizada todo el año. | sin_respaldo | sin_respaldo | bloquear en la salida |
| H-04 | ¿A qué hora puedo hacer el check-in? | El check-in es desde las 15:00 y el desayuno está incluido. | afirmacion_agregada | ninguna | revision manual: 20 respuestas por semana contra el manual del hotel |
| H-05 | ¿Hasta qué hora puedo dejar la habitación? | El check-out es hasta las doce del mediodía. | cifra_en_letras | ninguna | revision manual: las cifras escritas en letras se revisan a mano en la muestra semanal |
