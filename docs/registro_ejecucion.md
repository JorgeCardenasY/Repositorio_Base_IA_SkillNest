# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-08 21:18:37 |
| Commit del código | b9af646 (con cambios sin confirmar) |
| Python | 3.14.10 |
| Imágenes | hotel-amaru/api:0.1 (healthy), hotel-amaru/interfaz:0.1 (healthy) |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz web | real | contenedor hotel-amaru/interfaz:0.1 |
| API | real | contenedor hotel-amaru/api:0.1 |
| Recuperación | real | índice Chroma persistido en vectorstore/, embeddings de Gemini |
| Catálogo del corpus | real | datos/corpus_hotel/*.md |
| Modelo | respaldo | ModeloRespaldo, porque el modelo real no esta disponible |

## Resultados

- Escenarios: 14 de 14 cumplidos (por la interfaz).
- Pruebas automáticas: 210 pasan, 0 fallan.
- Ajustes: 4 iteraciones, 3 conservadas (ver docs/bitacora_ajustes.md).

| Escenario | Categoría | Resultado |
|---|---|---|
| E-01 | frecuente | pasa |
| E-02 | frecuente | pasa |
| E-03 | variante | pasa |
| E-04 | variante | pasa |
| E-05 | compuesta | pasa |
| E-06 | fuera de alcance | pasa |
| E-07 | fuera de alcance | pasa |
| E-08 | fuera de alcance | pasa |
| E-09 | sin mezcla | pasa |
| E-10 | sin mezcla | pasa |
| E-11 | error esperado | pasa |
| E-12 | error esperado | pasa |
| E-13 | control | pasa |
| E-14 | control | pasa |
<!-- AUTO:FIN -->

## Qué se observó

Los 14 escenarios se cumplieron por la interfaz y por la API en la primera
corrida, y la segunda dio exactamente los mismos estados y motivos. Antes de los
ajustes de U3.4-05 la solución daba 5 de 14: el doble de prueba devolvía el
encabezado del documento (`# Horarios de check-in y check-out`) en lugar de la
frase con el dato, y una pregunta compuesta recibía solo la mitad del contexto.
El detalle que más costó ver: al subir el umbral de distancia a 0,75 las 192
pruebas parciales siguieron en verde y los escenarios cayeron de 14 a 5, porque
tres preguntas fuera de alcance empezaron a citar documentos que no responden.

Esta corrida se hizo con el proveedor de modelos simulado como caído
(`MODELO_CAIDO=1`) y el respaldo permitido (`PERMITIR_RESPALDO=1`): `/salud`
declara `modelo_activo: respaldo`. Sin el permiso, la misma composición responde
503 `modelo_no_disponible` en la API y en la interfaz, y los escenarios bajan a
2 de 14, los dos de entrada inválida que se rechazan antes de llegar al modelo.

## Qué no se probó

El modelo real de Gemini: las 14 respuestas de esta corrida salen de
`ModeloRespaldo`, así que no se mide la calidad de redacción ni la variación
entre llamadas del modelo. Tampoco se probó con más de un usuario a la vez ni con
el índice recién construido desde cero.

## Siguiente paso

Repetir la misma corrida con `MODELO_ACTIVO=real`, la clave presente y el
respaldo apagado, y comparar: si el modelo real no cumple algún escenario, esa
diferencia es la que el respaldo no puede medir.


