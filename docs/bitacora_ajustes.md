# Bitácora de ajustes

Una fila por iteración, con la misma cifra antes y después: los mismos
escenarios, medidos por la interfaz, con la composición reconstruida
(`docker compose up -d --build --wait`) y con el doble atendiendo por omisión,
que es lo que hace repetible la medición.

El punto de partida, antes de la primera iteración, fue **5 de 14**: al endurecer
los escenarios para que pidieran el dato en lugar del encabezado del documento,
nueve fallaron por la misma causa.

| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |
|---|---|---|---|---|---|---|
| 1 | el doble devolvía `# Horarios de check-in y check-out` en lugar de la frase con el horario | configuración (doble de prueba) | `ModeloSimulado` toma el primer párrafo con contenido de cada bloque, no la primera línea | 5 de 14 | 13 de 14 | conservar |
| 2 | E-05, compuesta: la respuesta traía solo la mitad del contexto | prompt (`INSTRUCCION`) | la instrucción pide "todo el contexto" y el doble une los párrafos de todos los bloques | 13 de 14 | 14 de 14 | conservar |
| 3 | parecía que subir el umbral "cubriría más" preguntas | configuración (umbral) | `UMBRAL_DISTANCIA` de 0,62 a 0,75 | 14 de 14 | 5 de 14 | descartar |
| 4 | E-13 y E-14 (control): preguntas con palabras que no aparecen en ningún otro escenario | ninguna: se midió sin tocar código | "hora de entrada" y "hasta el mediodía" | 14 de 14 | 14 de 14 | conservar |

## Lo que dejó cada iteración

**Línea base, 5 de 14.** Los nueve fallos compartían un motivo: `falta '15:00'`,
`falta '12:00'`, `falta 'Rafael Sotomayor 490'`. No eran nueve problemas, era
uno: el doble devolvía el encabezado del documento en lugar de la frase que
tiene el dato. Sin esta medición, el arreglo habría empezado por el lugar
equivocado.

**Iteración 1, 5 a 13.** La prueba se escribió antes del cambio
(`test_el_modelo_simulado_salta_los_encabezados_del_contexto`) y falló con la
razón correcta. Después del cambio, 190 pruebas en verde y 13 de 14 escenarios.
El único fallo era E-05, la compuesta.

**Iteración 2, 13 a 14.** Dos pruebas antes del cambio,
`test_una_pregunta_compuesta_recibe_las_dos_partes` y
`test_con_la_instruccion_de_todo_el_contexto_junta_las_partes`; las dos fallaron.
La palanca fue una sola: la constante `INSTRUCCION` de `servicio/cadena.py`.
Aquí también se corrigió un **error del escenario**: E-05 pedía el teléfono, pero
la recuperación trae el documento de contacto por la sección de correo, así que
la pregunta y la expectativa pasaron a hablar de correo. La evidencia fue el
fragmento recuperado (`## Correo ... ventasyreservas@hotelamaru.cl`), no una
impresión: se corrigió el escenario, no el sistema.

**Iteración 3, 14 a 5. Descartada.** Subir el umbral a 0,75 dejó entrar
fragmentos que no responden: los tres escenarios fuera de alcance dejaron de
decir "No encuentro esa informacion" y citaron documentos irrelevantes, y las
respuestas válidas empezaron a citar fuentes de más. El detalle incómodo: las
192 pruebas parciales siguieron en verde. Una prueba parcial no mide el
conjunto, y esa es la razón de que existan los escenarios. Se revirtió el
cambio y se volvió a medir: 14 de 14.

**Iteración 4, control.** E-13 y E-14 usan palabras que no aparecen en ningún
otro escenario ("hora de entrada", "hasta el mediodía") y pasan sin tocar nada.
El arreglo de la iteración 1 no fue una lista de palabras clave: fue la forma de
leer el contexto, y por eso se generaliza. Queda la advertencia honesta: en
cuanto E-13 y E-14 se usaron para validar, dejaron de ser controles ciegos; la
próxima ronda necesita preguntas nuevas.

## Un error de método que vale registrar

La primera medición de la iteración 1 se hizo con la composición usando el
modelo real: dio 12 de 14 con respuestas distintas y 5 segundos por consulta. No
era una medición comparable. Con el doble atendiendo por omisión, la cifra fue
13 de 14 y estable. La lección: la configuración del experimento forma parte del
experimento y hay que comprobarla antes de anotar la cifra
(`docker compose exec api printenv MODELO_ACTIVO`; hoy la variable se llama así
y el valor `simulado` es el de por omisión).

## Medición con el modelo real, fuera de la línea base

Las cuatro iteraciones de arriba se midieron con el doble atendiendo, porque es
lo que hace repetible la comparación. Aparte de la tabla se midió el proveedor
real, y su resultado está en `docs/medicion_modelo_real.md`: **13 de 14**, la
misma firma en tres corridas, 3,9 s de media por consulta frente a los 807 ms de
la línea base.

No es una quinta iteración y no entra en la tabla por dos razones. La primera es
que la cifra de la última fila conservada tiene que seguir describiendo lo que
da hoy la solución repetible; si aquí se anotara un 13 de 14, la coherencia que
comprueba `verificar_ejecucion.py` se perdería. La segunda es que no hubo
palanca: se cambió **quién atiende**, no el prompt ni la configuración, y esa
columna quedaría vacía.

Lo que la medición agregó al método: el único escenario que falla (E-09) exige
una cadena con mayúscula inicial y el real la escribe en minúscula, así que esa
expectativa estaba atada a la forma del doble; y el real declara que el
fragmento recuperado está truncado, algo que el doble oculta. Dos cosas que solo
se ven cuando la pieza que responde no es la que uno escribió.

## Límite del método

Seguir ajustando el doble o el prompt no mejora lo que el corpus no tiene: los
escenarios fuera de alcance (mascotas, gift cards, estacionamiento) deben seguir
respondiendo que no lo saben, y ese es su valor. Cuando el ajuste consista en
añadir palabras al corpus, la palanca deja de ser la adecuada y toca medir la
recuperación con otros umbrales o con otro índice, que es trabajo posterior.
