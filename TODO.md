# TODO — Desbloquear Docker y cerrar la U3.3

Estado: **cerrado** el 09/12/2026 - los seis verificadores corrieron con Docker activo.
Creado: 09/12/2026. Cerrado el 09/12/2026 con el commit `b938510 fix(u3.3-13)`; el registro de la corrida esta en la tabla del final.
Ningún paso de este archivo cambia código del proyecto: son pasos de entorno y la corrida real de los verificadores que ya existen.

## Cómo retomar después del reinicio

1. Abrir una terminal en `/home/jorge/Escritorio/plantilla-repositorio-base`.
2. Ejecutar el **Paso 2** de este archivo (`id -nG | grep -w docker`).
3. Si el grupo ya está activo, seguir del **Paso 3** al **Paso 6**.
4. Si algo falla, este archivo y `git log --oneline -3` son el punto de retorno: el repositorio está limpio y sin cambios a medias.

## Diagnóstico (comprobado el 09/12/2026)

| Comprobación | Resultado real |
| --- | --- |
| `ls -l /var/run/docker.sock` | `srw-rw---- root docker`, modo **660**, sin ACLs → **correcto** |
| `getent group docker` | `docker:x:962:jorge` → **ya eres miembro** (en `/etc/group`) |
| `id -nG` | `jorge adm dialout …` → **sin `docker`** (la sesión no lo tiene activo) |
| `who -u` | sesión abierta el **2026-12-07 17:52** |
| `stat /etc/group` | modificado el **2026-12-08 16:12** (22 h después) |
| `docker --version` | 28.5.2 ✔ |
| `docker compose version` | v5.8.1 ✔ (plugin instalado en `~/.docker/cli-plugins`) |
| `systemctl is-active docker` | `active`; `dockerd` corre como root |

**Causa:** te agregaron al grupo `docker` después de que arrancara la sesión gráfica. Los grupos suplementarios se fijan al iniciar sesión y no se recargan en caliente, así que VS Code y su terminal siguen con los grupos del 7 de diciembre. Reiniciar (o cerrar y abrir sesión) vuelve a leer `/etc/group` y activa el GID 962.

**No es un problema de permisos mal puestos.** El socket ya está en `660 root:docker`, que es su valor correcto. `chmod 644` lo dejaría en `rw- r-- r--` y **ni el propio grupo `docker` podría conectarse** (el daemon exige lectura **y** escritura sobre el socket).

## Paso 1 — Activar el grupo en la sesión

Elige **una** opción:

- [x] **Opción A (la de este archivo): reiniciar el equipo.** `sudo systemctl reboot` o menú → Reiniciar.
- [x] **Opción B (sin reiniciar): cerrar sesión del escritorio** y volver a entrar.
- [x] ~~Opción C: `exec newgrp docker`~~ — descartada: `newgrp`/`sg` se bloquean sin tty interactivo (fue lo que colgó el intento con `sg docker -c 'docker ps'`).

## Paso 2 — Comprobar que el grupo está activo

- [x] `id -nG | grep -w docker` → debe imprimir `docker`.
- [x] `docker ps` → tabla vacía o con contenedores, **sin** `permission denied`.
- [x] `docker compose version` → `Docker Compose version v5.8.1` (el plugin vive en `~/.docker/cli-plugins`, sobrevive al reinicio).
- [x] `docker compose config --quiet` en la raíz del repositorio → sin salida y código 0.

Si el Paso 2 falla: repetir el Paso 1 con la otra opción. Si `id -nG` sigue sin `docker`, comprobar `getent group docker` y `sudo getent gshadow docker` (la línea `docker:!::jorge` no debe tener contraseña).

## Paso 3 — Construir las dos imágenes

Desde `/home/jorge/Escritorio/plantilla-repositorio-base`:

- [x] `docker build -t hotel-amaru/api:0.1 .`
- [x] `docker build -t hotel-amaru/interfaz:0.1 interfaz`
- [x] `docker image ls | grep hotel-amaru` → `hotel-amaru/api:0.1` y `hotel-amaru/interfaz:0.1`

Tarda varios minutos la primera vez (descarga de `python:3.11-slim` y de Chroma/LangChain).

## Paso 4 — Correr los verificadores, en este orden

El orden importa: lo que no gasta cuota va primero.

- [x] `./venv/bin/python verificar_dockerfile.py` → **7 de 7** (y `… interfaz/Dockerfile` → 7 de 7)
- [x] `./venv/bin/python buscar_secretos.py hotel-amaru/api:0.1` → **5 de 5** (sin imagen daba 4 de 5 por SEC-4)
- [x] `./venv/bin/python verificar_imagen.py` → **6 de 6** · cuesta 42 embeddings (solo la primera vez, volumen `volumen-verificacion-imagen`) + 15 casos
- [x] `./venv/bin/python verificar_stack.py` → **7 de 7** · cuesta 42 embeddings (volumen `hotel-amaru_indice`) + 15 casos; deja la composición apagada
- [x] `./venv/bin/python verificar_entrega.py` → **7 de 7** (ENT-7 depende de SEC-4)
- [x] `./venv/bin/python -m pytest -q` → **138 passed**

Requiere `GEMINI_API_KEY` en `.env` para las partes que indexan y consultan. Comprobar antes con `cat .env` (el archivo está fuera de git y debe tener la clave; hoy `.env.example` solo declara los nombres).

## Paso 5 — Actualizar la documentación

- [x] `docs/verificacion_cruzada.md`: pasar a `PASA` los criterios de las líneas 10-13 (**VC-3, VC-4, VC-5, VC-6**) con la evidencia real de la corrida.
- [x] `docs/verificacion_cruzada.md`: cerrar con `Decisión:` definitiva el **Hallazgo 2** (línea 18), el **Hallazgo 3** (línea 20) y el **Hallazgo 5** (línea 24); el **Hallazgo 1** (línea 16) ya está `aceptado` y el **Hallazgo 4** (línea 22) también.
- [x] `README.md`: nueva entrada en la bitácora antes de `## Autor` (línea 433) con la fecha de la corrida y los números reales.
- [x] `README.md`: ajustar la fila de estado si algún total cambia respecto de lo declarado (imagen 7/7 y 6/6, stack 7/7, secretos 5/5, entrega 7/7).
- [x] `TODO.md`: marcar las casillas o borrarlo en el commit final.

## Paso 6 — Commit

- [x] `git add docs/verificacion_cruzada.md README.md TODO.md`
- [x] `git commit` con fecha del día de la corrida, mensaje en el estilo de la secuencia: `docs(u3.3-09): cierra la verificacion del despliegue con docker activo`
- [x] `git log --oneline -3` y `git status --short` (árbol limpio).

## Criterios de hecho

Se considera superado el impass cuando, en una sola corrida sobre un clon limpio:

1. `id -nG` incluye `docker` y `docker ps` responde sin `permission denied`.
2. Las dos imágenes existen con la etiqueta `:0.1`.
3. `buscar_secretos.py` da **5 de 5**, `verificar_imagen.py` **6 de 6**, `verificar_stack.py` **7 de 7** y `verificar_entrega.py` **7 de 7**.
4. `pytest` sigue en **138 passed**.
5. `docs/verificacion_cruzada.md` no tiene ningún `FALLA` sin decisión y la bitácora refleja la corrida.
6. `TODO.md` queda marcado como cerrado o eliminado en el commit final.

## Qué NO hacer (para no empeorar el bloqueo)

- ❌ `chmod 644 /var/run/docker.sock` — deja el socket en `rw- r-- r--`; ni el grupo `docker` podría conectar. El valor correcto es **660**.
- ❌ `chmod 666 /var/run/docker.sock` — funciona, pero cualquier usuario del equipo pasa a controlar el daemon (root efectivo).
- ❌ `chown jorge /var/run/docker.sock` — `dockerd` lo recrea como `root:docker` al reiniciar y mientras tanto pierdes la protección.
- ❌ `chmod -R 644` en el repositorio — quita la `x` de `arranque.sh` (es el `ENTRYPOINT`) y de los directorios: rompe la imagen y DF-6.
- ❌ `chmod` sobre `/var/run` — rompe otros sockets y servicios del sistema.
- ❌ `docker compose down -v` sin querer — borra el volumen del índice y obliga a pagar los 42 embeddings otra vez.

## Rollback

- Si tras el Paso 1 Docker empeora: `sudo systemctl restart docker` y `sudo chown root:docker /var/run/docker.sock && sudo chmod 660 /var/run/docker.sock`.
- Si hay que deshacer la pertenencia al grupo: `sudo gpasswd -d jorge docker` (deja de tener acceso al daemon).
- Quitar el plugin de Compose instalado a mano: `rm ~/.docker/cli-plugins/docker-compose`.
- El repositorio no se toca hasta el Paso 5: `git status --short` limpio es el punto de retorno.

## Registro de la corrida (rellenar al terminar)

| Verificador | Esperado | Obtenido | Fecha |
| --- | --- | --- | --- |
| `verificar_dockerfile.py` | 7 de 7 | 7 de 7 (API) y 7 de 7 (interfaz) | 09/12/2026 |
| `buscar_secretos.py hotel-amaru/api:0.1` | 5 de 5 | 5 de 5 (también la interfaz) | 09/12/2026 |
| `verificar_imagen.py` | 6 de 6 | 6 de 6, con 15 de 15 casos | 09/12/2026 |
| `verificar_stack.py` | 7 de 7 | 7 de 7, con `down` sin restos | 09/12/2026 |
| `verificar_entrega.py` | 7 de 7 | 7 de 7 (6 criterios y 7 hallazgos) | 09/12/2026 |
| `pytest` | 138 passed | 138 passed | 09/12/2026 |
