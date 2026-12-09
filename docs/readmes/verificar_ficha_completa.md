# verificar_ficha_completa.py

**Ubicación:** [`verificar_ficha_completa.py`](../../verificar_ficha_completa.py)

## Qué hace

Verifica la ficha entera: las secciones 1 a 3 (reutilizando `verificar_ficha.verificar`), que las secciones 4 y 5 no conserven marcas, el formato y la cobertura de los criterios, el plan por hitos y el registro de la revisión cruzada. Se detiene en la primera capa que tenga errores.

## Uso

```bash
python verificar_ficha_completa.py
# Ficha verificada: las cinco secciones son coherentes     (código 0)
```

Si falta el registro de la revisión:

```
ERROR: falta docs/revision_alcance.md: registra la revision cruzada

1 problema(s) por resolver                                   (código 1)
```

## Las cinco capas

| Orden | Qué comprueba | Función | Si falla |
|---|---|---|---|
| 1 | Secciones 1 a 3 | `verificar` (de `verificar_ficha.py`) | Se detiene |
| 2 | Sin marcas `[PENDIENTE]` ni `[COMPLETAR]` en 4 y 5 | `verificar_pendientes` | Se detiene |
| 3 | Criterios y plan por hitos | `verificar_criterios` + `verificar_plan` | Se detiene antes de leer la revisión |
| 4 | Registro: 2 hallazgos o más, una `Decisión:` por hallazgo | `verificar_revision` | Muestra los errores |
| 5 | Cierre | — | `Ficha verificada: las cinco secciones son coherentes` |

## Qué exige de los criterios y del plan

- Cada criterio indica qué RF o RNF cubre, y ese id existe.
- Cada imprescindible y cada RNF tiene al menos un criterio (aquí: 4 RF + 3 RNF = 7 criterios, uno por cada uno).
- Entre 3 y 6 hitos; ninguno sin `Cubre:` ni sin `Se comprueba con:`; ningún id inventado.
- Los hitos suman como mucho `disponibles − margen`.
- Cada imprescindible tiene un hito y cada criterio lo comprueba algún hito: no hay criterios decorativos.
- Aviso, no error: un criterio sin ningún número ni texto entre comillas, que probablemente es vago.

## Ojo con

- **El patrón de hallazgo también llegó dañado** en la transcripción (`(?: [)]*)?`); aquí es `(?: \([^)]*\))?`, que acepta `- Hallazgo 1: texto` y `- Hallazgo 1 (criterio 4): texto`.
- **La línea `Decisión:` necesita exactamente dos espacios y la palabra en minúscula.** Con un tabulador, con cuatro espacios, con `Decision` sin tilde o con `Aceptado` en mayúscula, el verificador dice que falta la decisión. En VS Code, "Representar espacios en blanco" ayuda a verlo.
- **Se detiene por capas a propósito**: si mostrara todos los errores de golpe, la mayoría serían consecuencias de los primeros.

Atte.-</br>
_Jorge Cárdenas Yañez_
