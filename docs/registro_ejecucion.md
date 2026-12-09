# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-08 21:23:13 |
| Commit del código | d78de51 (sin cambios) |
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

Fuera de esta evidencia, la solución también se midió con el proveedor real y el
respaldo apagado: 13 de 14, con E-09 como único fallo. El detalle, las latencias
y la explicación de ese fallo están en `docs/medicion_modelo_real.md`.

## Qué no se probó

Esta corrida la respondió `ModeloRespaldo`: las 14 respuestas salen del doble, así
que aquí no se mide la calidad de redacción ni la variación entre llamadas del
proveedor. Eso se midió aparte el 08-12-2026 y quedó en
`docs/medicion_modelo_real.md` (13 de 14, 3,9 s de media); es una medición fechada
y no esta evidencia. Tampoco se probó con más de un usuario a la vez, ni con el
índice recién construido desde cero, ni con la cuota realmente agotada: la caída
del proveedor está simulada con `MODELO_CAIDO=1`.

## Siguiente paso

Corregir el contrato de `ModeloReal.generar` para que devuelva texto —con
`langchain-google-genai` 4.5.2 entrega una lista de bloques y solo `texto_de` la
aplana— y destrabar las tres pruebas del modelo real, que hoy se omiten incluso
con la clave presente: la fixture `entorno_limpio` la borra en cada prueba.


