# verificar_decisiones.py

**Ubicación:** [`verificar_decisiones.py`](../../verificar_decisiones.py)

## Qué hace

Cruza los documentos de decisiones y limitaciones con el resto del proyecto. Las
dos primeras reglas miran la forma de `docs/decisiones.md`; la tercera y la
sexta, lo que el `README` dice de ellas; la cuarta y la quinta comparan
`docs/limitaciones.md` con lo que el código declara de verdad; la séptima
comprueba que lo que halló la prueba de transferencia tenga su fila.

Lo que distingue a este verificador es de dónde saca la lista de limitaciones:
no del documento nuevo, sino del código. Lee los ataques con hallazgo de
limitación (`A-07`), las sondas con su decisión escrita (`H-04`, `H-05`), los
escenarios de las dos matrices con hallazgo de limitación (`MP-08`) y las
observaciones de producto de `transferencia.py` (`T-05`, `T-06`). Si el
documento se escribiera a sí mismo, podría crecer con excusas que nadie observó.

## Uso

```bash
python verificar_decisiones.py
```

```
PASA  DEC-1 decisiones -> 8 decisiones con sus cinco campos
PASA  DEC-2 costos reales -> cada decision dice que descarto y que
      cuesta
PASA  DEC-3 README cita -> el README cita 8 decisiones y enlaza los
      dos documentos
PASA  DEC-4 limitaciones -> 6 origenes declarados, todos en 6
      limitaciones
PASA  DEC-5 limitaciones utiles -> cada limitacion dice efecto,
      decision y riesgo
PASA  DEC-6 README las lista -> el README menciona las 6 limitaciones
PASA  DEC-7 transferencia -> lo que hallo la prueba esta en
      limitaciones.md

7 de 7 comprobaciones cumplidas
```

Devuelve código 0 solo si se cumplen las siete. No usa Docker, no necesita clave
y no gasta cuota.

## Qué reglas comprueba

| Id | Qué comprueba |
| --- | --- |
| DEC-1 | Cada decisión tiene sus cinco campos (`Estado`, `Contexto`, `Decisión`, `Alternativas descartadas`, `Costo`), un estado válido y hay al menos cinco |
| DEC-2 | Las alternativas y el costo dicen algo más que «ninguna»: al menos 30 caracteres |
| DEC-3 | El `README` cita cada decisión vigente, no cita ninguna que no exista y enlaza los dos documentos |
| DEC-4 | Lo que el código declara y lo registrado en la tabla son el mismo conjunto, en las dos direcciones |
| DEC-5 | Cada fila dice su efecto y su decisión, apunta a un riesgo que existe, en estado `parcial` o `aceptada`, y ese riesgo lista el origen entre sus `limites` |
| DEC-6 | El `README` menciona cada limitación registrada con su identificador |
| DEC-7 | Cada observación de producto de la prueba de transferencia tiene su fila y aparece en el origen de esa fila |

## Ojo con

- **Las barras verticales dentro de una celda.** El lector de la tabla separa por
  `|`: una barra de más no da error, la fila deja de leerse y DEC-4 dice que
  falta una limitación que sí está escrita. Se cuentan las filas leídas con
  `python -c "from verificar_decisiones import leer_limitaciones; print(len(leer_limitaciones()))"`.
- **El campo `Costo` no es decorativo.** Toda decisión cuesta algo; si no sabes
  qué, todavía no la entiendes. Citar una `LIM-xx` en el costo es la forma de
  enlazar los dos documentos.
- **Un riesgo que no reconoce el origen.** Si `R-10` dejara de listar `T-05` en
  sus `limites`, DEC-5 lo dice aunque la fila exista: la matriz y el documento de
  limitaciones se estarían contradiciendo. Se corrige el riesgo y se regenera la
  matriz con `python riesgos.py --escribir`.
- **El `README` cita identificadores con `\b`.** Un pedido como `PED-1001` no se
  lee como la decisión `D-10`, y una decisión que el `README` deja de citar
  aparece en DEC-3 como tarea.
- **No genera nada.** Los documentos se escriben a mano; este verificador solo
  los cruza. Los fallos se provocan quitando un campo, una fila o una cita.

Atte.-</br>
_Jorge Cárdenas Yañez_
