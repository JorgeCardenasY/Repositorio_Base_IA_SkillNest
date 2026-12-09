# verificar_transferencia.py

**Ubicación:** [`verificar_transferencia.py`](../../verificar_transferencia.py)

## Qué hace

Revisa la prueba de transferencia con seis reglas, imprime una línea por regla y termina con código 0 solo si se cumplen las seis. Las cuatro primeras miran los datos; las dos últimas, el proyecto: que cada arreglo anotado aparezca de verdad donde se dijo, y que el registro escrito no esté viejo.

Es lo que convierte las observaciones en tareas. Con la primera pasada recién anotada da 4 de 6, y las dos que fallan dicen exactamente qué falta: la meta y los cuatro arreglos del documento.

## Uso

```bash
python verificar_transferencia.py
```

```
PASA  TRA-1 estructura -> 6 observaciones completas
PASA  TRA-2 meta cumplida -> la pasada 2 llego en 1 min y sin
      preguntas
PASA  TRA-3 preguntas -> las preguntas de cada pasada coinciden
PASA  TRA-4 arreglos aplicados -> 4 arreglos aparecen donde se dijo
PASA  TRA-5 producto declarado -> lo que es del producto se declara
      como limitacion
PASA  TRA-6 registro vigente -> registro ae5e406a9d11

6 de 6 comprobaciones cumplidas
```

## Qué reglas comprueba

| Id | Qué comprueba |
| --- | --- |
| TRA-1 | Cada observación tiene sus ocho campos, un id único, una causa válida y un estado válido |
| TRA-2 | La última pasada llegó a una respuesta, en el tiempo de la meta y sin salirse de los documentos |
| TRA-3 | Las salidas de los documentos de cada pasada son las observaciones que las cuentan |
| TRA-4 | La frase de cada `verificacion` existe en el archivo citado |
| TRA-5 | Cada observación de producto apunta a `LIM-xx` y queda `declarada` |
| TRA-6 | La huella del registro escrito es la de los datos de ahora |

## Ojo con

- **TRA-4 mira el archivo, no tu memoria.** Si mejoraste el documento y la frase cambió, hay que actualizar la `verificacion` en `transferencia.py`; el arreglo sigue hecho.
- **TRA-2 no se puede saltar**: una pasada nueva que no cumpla la meta deja el verificador en 1, y eso es lo honesto. Se arreglan los documentos y se hace otra pasada.
- **TRA-5 no juzga si la limitación es razonable**, solo que esté declarada con su `LIM-xx`. Que la limitación esté escrita y explicada se comprueba en la unidad siguiente.
- **`--comprobar` no existe aquí**: esta es una comprobación de datos, no un generador. Los fallos se provocan cambiando una observación o un dato del registro.

Atte.-</br>
_Jorge Cárdenas Yañez_
