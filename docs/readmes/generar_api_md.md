# generar_api_md.py

**Ubicación:** [`generar_api_md.py`](../../generar_api_md.py)

## Qué hace

Escribe [`docs/api.md`](../api.md) combinando dos fuentes: el contrato que FastAPI construye del código —título, resumen, reglas de cada campo y estados posibles— y las peticiones de [`ejemplos_api.py`](ejemplos_api.md), que ejecuta contra la aplicación en memoria. Ninguna respuesta del documento está escrita a mano.

Con `--comprobar` regenera el texto, lo compara con el archivo y falla si difieren. Es lo que convierte el documento en algo que no puede quedar viejo sin que alguien se entere.

## Uso

Se ejecuta desde la raíz del repositorio y no necesita clave ni Docker: los ejemplos corren contra la aplicación en memoria con el cliente de pruebas de FastAPI. Tarda menos de un segundo.

```bash
python generar_api_md.py
```

```
escrito docs/api.md: 7 ejemplos ejecutados
```

```bash
python generar_api_md.py --comprobar
```

```
docs/api.md esta al dia con el servicio
```

## Qué hace por dentro

| Función | Qué hace |
| --- | --- |
| `regla()` | Resume las restricciones de un campo: «3 a 500 caracteres», «formato `^…$`» |
| `esquema_de()` | Resuelve la referencia `$ref` del contrato hasta el esquema del campo |
| `curl()` | Arma el comando que repite el ejemplo a mano, con cabecera y cuerpo si es POST |
| `ejecutar()` | Hace la petición con `TestClient` y devuelve estado y cuerpo reales |
| `ruta_de()` | Asocia `/documentos/03_horarios.md` a `/documentos/{nombre}` |
| `seccion_operacion()` | Junta una operación: resumen, parámetros, cuerpo, estados y sus ejemplos |
| `seccion_errores()` | El formato común de error, campo por campo, leído del esquema `Error` |
| `sin_ejemplos()` | Nombra las operaciones que ningún ejemplo ilustra |
| `documento()` | El texto completo, listo para escribir |
| `main()` | Los dos modos: escribir o comprobar |

## Qué devuelve

Código 0 si escribió el documento o si el que está en disco coincide con el servicio. Código 1 si falta un ejemplo para alguna operación, si el documento está desactualizado o si todavía no existe. Los tres mensajes son distintos, porque el arreglo es distinto en cada caso.

## Ojo con

- **No se edita `docs/api.md` a mano.** El comprobador lo deshace en la siguiente ejecución. Si falta algo, se agrega al generador o a los ejemplos.
- **La nota de `/consulta` es lo único escrito a mano en la sección**, y habla de los ejemplos, no de la respuesta: dice por qué el caso de éxito no se puede ejecutar sin clave.
- **El orden de los campos del JSON es el del servicio.** Si cambia el orden en el esquema, el documento cambia y `--comprobar` lo ve como desfase: se regenera, no se «arregla» el archivo.
- **Un parámetro nuevo en una ruta** aparece solo en el documento, con su regla, sin tocar el generador. Es lo que se gana al leer el contrato en vez de copiarlo.
- **Los mensajes de pydantic vienen en inglés** («String should match pattern…») porque son lo que el servicio devuelve de verdad. Traducirlos en el documento sería mentir.

Atte.-</br>
_Jorge Cárdenas Yañez_
