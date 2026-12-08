# verificar_entrega.py

**Ubicación:** [`verificar_entrega.py`](../../verificar_entrega.py)

## Qué hace

Revisa el conjunto de lo que se entrega, lo que no cubren los verificadores anteriores: que la composición sea válida y con dos servicios, que el `README` tenga las seis secciones con su título exacto, que explique cada variable de `.env.example`, que no nombre archivos inexistentes, que documente cada puerto publicado, que el registro de verificación cruzada siga el formato acordado y que `buscar_secretos.py` termine completo. Siete comprobaciones, ninguna construye imágenes.

## Uso

```bash
python verificar_entrega.py
```

Salida esperada:

```
PASA  ENT-1 composicion con dos servicios -> servicios ['api', 'interfaz'] con depends_on
PASA  ENT-2 README con las secciones -> las 6 secciones estan
PASA  ENT-3 variables explicadas -> el README explica ['GEMINI_API_KEY', 'ENTORNO', 'MODELO', 'DEEPSEEK_API_KEY']
PASA  ENT-4 archivos citados existen -> existen los 41 archivos que cita
PASA  ENT-5 puertos documentados -> el README documenta los puertos ['8000', '8080']
PASA  ENT-6 verificacion cruzada registrada -> 6 criterios y 5 hallazgos
PASA  ENT-7 sin secretos -> 5 de 5 comprobaciones cumplidas

7 de 7 comprobaciones cumplidas
```

## Qué hace por dentro

| Id | Qué comprueba |
| --- | --- |
| ENT-1 | `docker compose config` válido, dos o más servicios, sin `latest` y con `depends_on` |
| ENT-2 | Las seis secciones del `README` con su nombre exacto |
| ENT-3 | Cada variable de `.env.example` aparece explicada en el `README` |
| ENT-4 | Cada archivo citado entre acentos graves existe de verdad |
| ENT-5 | Cada puerto publicado por la composición está documentado |
| ENT-6 | `docs/verificacion_cruzada.md` tiene los seis criterios y cada hallazgo su decisión |
| ENT-7 | `buscar_secretos.py` termina con todas sus comprobaciones |

`configuracion()` llama a `docker compose config --format json` y trabaja sobre la composición resuelta, no sobre el texto del archivo: así valen tanto los puertos escritos a mano como los que vienen de variables. ENT-4 resuelve cada nombre por ruta directa y, si no existe, por nombre de archivo en cualquier carpeta, porque el `README` cita a veces `servicio/main.py` y a veces solo `logica.py`. La sección de bitácora queda fuera de esa comprobación: narra archivos que se crearon y se eliminaron en unidades anteriores.

## Qué recibe y qué devuelve

No recibe argumentos. Lee `README.md`, `compose.yaml`, `.env.example` y `docs/verificacion_cruzada.md`, y ejecuta `buscar_secretos.py` como subproceso para ENT-7. Cada función devuelve `(ok, evidencia)`; `ejecutar()` imprime una línea por comprobación y devuelve 0 o 1.

## Ojo con

- **ENT-2 es literal**: cambiar un título del `README` (por ejemplo `## Cómo detener` por `## Apagado`) rompe la comprobación, aunque el contenido sea correcto.
- ENT-6 acepta hallazgos con decisión `aceptado`, `rechazado` o `aplazado`, o la frase `Sin hallazgos`: lo que no acepta es un criterio en `FALLA` sin explicación ni decisión.
- ENT-7 hereda el estado de `buscar_secretos.py`: sin la imagen construida, SEC-4 falla y ENT-7 con él (4 de 5).
- ENT-1 y ENT-5 necesitan el plugin `docker compose`; sin él, la composición no se puede resolver y ambas fallan.

Atte.-</br>
_Jorge Cárdenas Yañez_
