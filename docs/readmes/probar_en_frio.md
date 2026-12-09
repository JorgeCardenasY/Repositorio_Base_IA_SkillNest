# probar_en_frio.py

**Ubicación:** [`probar_en_frio.py`](../../probar_en_frio.py)

## Qué hace

Clona el repositorio en una carpeta temporal y sigue el README del clon al pie de la letra: ejecuta los comandos de instalación, corre las pruebas, arranca el servicio con el comando que el README da para no usar Docker y hace una consulta. Cinco pasos, y código 0 solo si se cumplen los cinco.

Es la diferencia entre «el README es coherente con la carpeta de trabajo» y «lo que llegaría a otra persona funciona». Un clon solo recibe lo que está en un commit: si el README o un archivo de requisitos se quedó sin guardar, lo dice.

## Uso

```bash
git add README.md probar_en_frio.py
git commit -m "unidad 3.6: README tecnico y su prueba en frio"
python probar_en_frio.py
```

Se ejecuta desde la raíz del repositorio y tarda unos diez segundos.

Salida real, con la composición apagada para que el puerto esté libre:

```
PASA  FRIO-1 clon limpio -> 255 archivos llegan desde git
PASA  FRIO-2 instalacion -> 1 comandos del README terminaron bien; 2
      se dan por hechas
PASA  FRIO-3 pruebas -> 252 passed, 3 skipped, 19 warnings in 2.15s
PASA  FRIO-4 arranque -> /salud responde 200 {'estado': 'ok',
      'entorno': 'desarrollo', 'modelo': 'sin clave', 'modelo_activo':
      'simulado', 'motivo': None}
PASA  FRIO-5 consulta -> sin clave: 500, y el registro nombra
      GEMINI_API_KEY

5 de 5 pasos cumplidos
```

## Qué hace por dentro

| Id | Qué comprueba |
| --- | --- |
| FRIO-1 | `git clone .` trae archivos, y cuenta cuántos (`git ls-files`) |
| FRIO-2 | Cada comando de instalación del README del clon termina con 0 |
| FRIO-3 | El comando de pruebas que documenta el README termina bien en el clon |
| FRIO-4 | El comando de arranque sin Docker deja `/salud` respondiendo 200 |
| FRIO-5 | La consulta responde lo que el README promete: 200 con fuentes si hay clave, fallo explicado si no |

`bloques_de()` lee los bloques de código de una sección; `lineas_de_codigo()` devuelve el primero que cumple una condición, y así el arranque sale del propio README: si el documento cambia, la prueba lo sigue. El puerto se lee de `--port` en ese comando, no de una constante.

## Qué recibe y qué devuelve

No recibe argumentos. Necesita `git`, un entorno con las dependencias de `requirements-dev.txt` y el puerto del comando de arranque libre. Imprime una línea por paso, ajustada a 70 columnas, y devuelve 0 solo si se cumplen los cinco; con uno que falle, 1.

## Ojo con

- **Usa el entorno que ya está activo**, no crea uno nuevo: aislar el clon obliga a descargar cuarenta ruedas y a compilar, y lo que este paso debe cazar es que `requirements-dev.txt` llegue en el clon. Las líneas que se dan por hechas (`git clone`, `python -m venv`, la activación) se nombran en la salida de FRIO-2.
- **Si el puerto está ocupado, FRIO-4 falla**: es lo que pasa con la solución levantada en Docker. `docker compose down` y repetir.
- **Sin clave no hay consulta feliz**: `servicio` arranca, `/salud` informa `sin clave` y `/consulta` falla porque los embeddings la necesitan. FRIO-5 comprueba esa rama y que el registro nombre `GEMINI_API_KEY`; con la clave exportada comprueba la rama de 200 con fuentes.
- **Provoca el fallo, no lo esquives**: quitar `requirements-dev.txt` del control de versiones con `git rm --cached` hace que el verificador del README siga aprobando —el archivo está en la carpeta— y que esta prueba falle. Es exactamente su trabajo.

Atte.-</br>
_Jorge Cárdenas Yañez_
