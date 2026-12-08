# verificar_stack.py

**Ubicación:** [`verificar_stack.py`](../../verificar_stack.py)

## Qué hace

Comprueba la composición de los dos servicios de punta a punta: valida el archivo, la levanta, espera a que ambos servicios queden sanos, habla con la API publicada, comprueba que la interfaz alcanza la API por el nombre del servicio, ejecuta los casos del hotel y apaga. Siete comprobaciones.

## Uso

```bash
python verificar_stack.py
```

Salida esperada (resumida):

```
PASA  STK-1 composicion valida -> docker compose config sin errores
PASA  STK-2 la composicion levanta -> servicios api e interfaz
PASA  STK-3 servicios sanos -> api healthy, interfaz healthy
PASA  STK-4 la API responde el contrato -> 200 con respuesta y fuentes
PASA  STK-5 la interfaz alcanza la API -> http://api:8000 alcanzable
PASA  STK-6 los 15 casos del hotel pasan -> 15 de 15
PASA  STK-7 apagado limpio -> no quedan contenedores de la composicion

7 de 7 comprobaciones cumplidas
```

## Qué hace por dentro

| Id | Qué comprueba |
| --- | --- |
| STK-1 | `docker compose config` lee la composición sin errores |
| STK-2 | `docker compose up -d --build` deja los servicios en marcha |
| STK-3 | `docker compose ps` los muestra en `healthy`, no solo en `running` |
| STK-4 | La API publicada responde el contrato de `/consulta` |
| STK-5 | `/salud` de la interfaz informa `alcanzable: true` |
| STK-6 | La tabla de `casos.py` pasa contra la API de la composición |
| STK-7 | `docker compose down` no deja contenedores de la composición |

`esperar_sanos()` consulta `ps` hasta que todos los servicios estén sanos, con un límite de 120 segundos: una composición recién construida indexa el corpus antes de responder, y esperar por tiempo fijo fallaría por lento. `compose()` centraliza las llamadas.

## Qué recibe y qué devuelve

No recibe argumentos. Usa los puertos publicados por la composición (`8000` y `8080`); si se cambian en `compose.yaml`, hay que cambiarlos también al principio del script. `ejecutar()` imprime una línea por comprobación y devuelve el código 0 o 1.

## Ojo con

- **Deja la composición apagada al terminar**: STK-7 forma parte de la verificación. Si se quiere usar el stack después, hay que volver a `docker compose up -d`.
- **Gasta cuota**: la primera corrida indexa el corpus en el volumen `hotel-amaru_indice` (42 embeddings) y STK-4 y STK-6 hacen consultas reales.
- La construcción de las dos imágenes tarda; el límite de 120 segundos es para los servicios, no para el `build`.
- Necesita el plugin `docker compose` instalado (`docker compose version`); no sirve el binario antiguo `docker-compose`.

Atte.-</br>
_Jorge Cárdenas Yañez_
