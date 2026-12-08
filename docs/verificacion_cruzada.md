# Verificación cruzada del despliegue
Revisor: Jorge Cárdenas Yañez (autorrevisión)
Repositorio revisado: Repositorio_Base_IA_SkillNest (rama main)
Fecha: 2026-12-09
Se siguió únicamente: README.md

## Resultado por criterio
- VC-1 (clon limpio): PASA - clon nuevo con `git clone` y `docker compose config --quiet` en /tmp/revision-limpia: validó sin imprimir nada y el clon trae versionados Dockerfile, compose.yaml, .dockerignore, .env.example, interfaz/Dockerfile, interfaz/main.py y requirements-dev.txt.
- VC-2 (configuración documentada): PASA - .env.example lista GEMINI_API_KEY, ENTORNO, MODELO y DEEPSEEK_API_KEY, y la sección Configuración del README explica cada una con su tipo, de dónde sale y qué pasa si falta.
- VC-3 (arranque con un comando): PASA - con el plugin de Compose instalado y el grupo docker activo, `docker build` produjo hotel-amaru/api:0.1 (715 MB) y hotel-amaru/interfaz:0.1 (154 MB), y `docker compose up -d` dejó los dos servicios en marcha.
- VC-4 (servicios sanos y alcanzables): PASA - `docker compose ps` mostró api e interfaz en healthy; /salud respondió en el puerto 8000 (entorno desarrollo, 10 documentos) y la interfaz en el 8080 alcanzó http://api:8000.
- VC-5 (comportamiento verificable): PASA - `python verificar_stack.py` da 7 de 7 (STK-1 a STK-7, con 15 de 15 casos contra la API de la composición) y `python verificar_imagen.py` da 6 de 6 sobre la imagen sola, también con 15 de 15 casos.
- VC-6 (sin secretos y apagado limpio): PASA - `python buscar_secretos.py hotel-amaru/api:0.1` da 5 de 5 y lo mismo con hotel-amaru/interfaz:0.1; `python verificar_stack.py` cierra con STK-7: `docker compose down` no deja contenedores.

## Hallazgos
- Hallazgo 1 (VC-3): el comando `docker compose` no existía en el equipo; `docker --version` respondía pero `docker compose version` daba "unknown command: docker compose".
  Decisión: aceptado - se instaló el plugin oficial de Compose (v5.8.1) en ~/.docker/cli-plugins; `docker compose version` y `docker compose config --quiet` ya funcionan.
- Hallazgo 2 (VC-4): `docker compose up` requiere el daemon y la sesión no tenía permiso sobre /var/run/docker.sock ("permission denied while trying to connect to the Docker daemon socket").
  Decisión: aceptado - la sesión era anterior al cambio en /etc/group; con el grupo docker activo `docker ps` responde, y el socket se dejó como estaba (root:docker, 660), que es lo correcto.
- Hallazgo 3 (VC-5): sin acceso al daemon, `verificar_stack.py` no puede levantar la composición, y `verificar_imagen.py` tampoco construir el contenedor.
  Decisión: aceptado - depende del hallazgo 2; con el daemon accesible los dos verificadores se ejecutaron completos (7 de 7 y 6 de 6).
- Hallazgo 4 (VC-6): el .env.example traía `GEMINI_API_KEY=tu_llave_aqui` y `DEEPSEEK_API_KEY=tu_llave_aqui`, valores de ejemplo con forma de secreto que SEC-2 marcaba como fallo.
  Decisión: aceptado - se dejaron ambas variables vacías y el archivo pasó a declarar los nombres con su tipo y su origen.
- Hallazgo 5 (VC-6): SEC-4 necesita la imagen en el equipo (`docker image inspect hotel-amaru/api:0.1`) y no existía.
  Decisión: aceptado - se construyeron las dos imágenes; al correr SEC-4 apareció el hallazgo 6.
- Hallazgo 6 (VC-6): con la imagen construida, SEC-4 daba FALLA por `GPG_KEY`, la clave pública de firma que las imágenes oficiales de Python declaran en su ENV y que la imagen derivada hereda; no es un secreto y no lo añadía el proyecto.
  Decisión: aceptado - SEC-4 descuenta los pares que ya trae la imagen base del FROM y solo informa lo que añade la imagen propia; se comprobó con una imagen de prueba que declara GEMINI_API_KEY, y esa sí sigue dando FALLA.
- Hallazgo 7 (VC-3): requirements.txt, generado con `pip freeze` sobre Python 3.14, fijaba numpy==2.5.5, versión que exige Python 3.12 o superior, y la construcción sobre python:3.11-slim fallaba en el paso de pip install.
  Decisión: aceptado - numpy quedó en 2.4.6, la última con ruedas para 3.11, con el motivo escrito en el propio archivo; el proyecto no importa numpy directamente, solo lo arrastra chromadb.
- Hallazgo 8 (VC-5): en el clon limpio, `pytest` no llegaba a recolectar: `src/test_orquestacion.py` importa `enrutamiento`, que construye el modelo al importarse, y sin `.env` el cliente exige una clave de Gemini que no existe.
  Decisión: aceptado - el test fija una clave de relleno con `os.environ.setdefault` antes del import, porque sustituye el modelo por dobles y no hace llamadas; el clon sin `.env` vuelve a dar 138 casos aprobados.
