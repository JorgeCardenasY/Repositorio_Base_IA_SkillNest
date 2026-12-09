# verificar_todo.py

**Ubicación:** [`verificar_todo.py`](../../verificar_todo.py)

## Qué hace

Ejecuta los verificadores del repositorio en orden, imprime una línea por script con su recuento `n de m` y su tiempo, y sale con código 0 solo si todos los que corrió están en verde. No reimplementa ninguna comprobación: cada verificador ya sabe correr solo, imprimir sus reglas y devolver 0 o 1; esta puerta los llama y lee su recuento. Si una regla cambia, cambia en su verificador y la tabla la recoge sin tocar este archivo.

Por defecto corre los que no necesitan nada externo y deja fuera los que necesitan la imagen o la composición (`verificar_ejecucion.py`, `verificar_entrega.py`, `buscar_secretos.py`, `verificar_imagen.py`, `verificar_stack.py`, `probar_en_frio.py`) y el que gasta cuota de embeddings (`verificar_mitigaciones.py`). Una puerta que tarda minutos o cuesta dinero deja de usarse; `--completo` los incluye y avisa de qué familia entró.

## Uso

```bash
python verificar_todo.py
python verificar_todo.py --solo readme
python verificar_todo.py --seguir
python verificar_todo.py --completo
python verificar_todo.py --lista
```

Salida real de `--lista`, que es también la documentación de qué hay y qué cuesta cada uno:

```
verificador                  familia qué comprueba
verificar_decisiones.py      rapido  decisiones, limitaciones y su cruce
verificar_dockerfile.py      rapido  las siete reglas del Dockerfile
verificar_ficha.py           rapido  la forma de la ficha de diseño
verificar_ficha_completa.py  rapido  las cinco secciones de la ficha
verificar_matriz.py          rapido  la Matriz de Pruebas y su registro
verificar_registro.py        rapido  el registro de la ejecución completa
verificar_transferencia.py   rapido  la prueba de transferencia
verificar_servicio.py        rapido  los criterios CA-01 a CA-04
verificar_riesgos.py         rapido  la matriz y la evidencia de cada riesgo
verificar_parciales.py       rapido  plan de pruebas y aislamiento
verificar_readme.py          rapido  las ocho reglas del README y la suite
verificar_ejecucion.py       docker  escenarios, bitácora y la solución arriba
verificar_entrega.py         docker  la entrega completa y la composición
buscar_secretos.py           docker  los secretos del repositorio y de la imagen
verificar_imagen.py          docker  la imagen en ejecución, seis comprobaciones
verificar_stack.py           docker  la composición levantada y apagada
probar_en_frio.py            docker  el README sobre un clon limpio
verificar_mitigaciones.py    cuota   ataques, índice doble y fugas
```

Salida real de `--solo readme`:

```
Ejecutando 1 verificadores

PASA  8 de 8       verificar_readme.py          3,7 s

1 de 1 verificadores en verde
```

## Qué hace por dentro

| Pieza | Qué hace |
| --- | --- |
| `VERIFICADORES` | La lista de los dieciocho scripts con su familia y lo que comprueban; el orden es el de ejecución: primero los que solo leen, después los que corren la suite, al final los caros |
| `FAMILIAS` | `rapido` se ejecuta por defecto; `docker` necesita la imagen o la composición; `cuota` gasta embeddings |
| `seleccionar()` | Filtra por nombre si hay `--solo`, y por familia si no; un nombre que no existe se detiene con el mensaje en vez de ejecutar cero verificadores y salir en verde |
| `ejecutar()` | Corre el script con `sys.executable` (el del entorno virtual, no `python` a secas), desde la raíz y con un tope de 900 segundos |
| `leer_recuento()` | Toma el último `n de m` de la salida; si el script no lo imprime, la línea dice `sin recuento` |
| `leer_fallos()` | Devuelve las líneas que empiezan por `FALLA`, que son las únicas que se muestran cuando algo va mal |

## Ojo con

- **Se detiene en el primer fallo** sin `--seguir`, igual que `verificar_ficha_completa.py`: un fallo temprano suele explicar los siguientes y una lista de fallos encadenados no se lee. Con `--seguir` corre todo y resume al final qué revisar.
- **`--solo` ignora las familias a propósito**: si alguien nombra `imagen`, sabe que va a construir y arrancar. Lo que no puede es pedir un nombre que no existe y recibir un verde de cero verificadores.
- **Dos verificadores no imprimen recuento**: `verificar_ficha.py` y `verificar_ficha_completa.py` escriben una frase («Ficha verificada: …»). La puerta respeta su código de salida y muestra `sin recuento`; no se les añade un contador postizo.
- **`buscar_secretos.py` va con los de Docker** aunque la mayoría de sus reglas lean archivos: SEC-4 compara la imagen con su base, y sin imagen no puede cumplir su contrato.
- **`verificar_defectos.py` no está en la lista**: no es un verificador autónomo, pide archivo, texto viejo, texto nuevo y prueba. Se usa a mano cuando se quiere ver que una prueba detecta un defecto.

Atte.-</br>
_Jorge Cárdenas Yañez_
