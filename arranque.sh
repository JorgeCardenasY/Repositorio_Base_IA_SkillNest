#!/bin/sh
# Arranque del contenedor del Hotel Amaru (U3.3-02).
#
# El índice vectorial no viaja en la imagen: se genera una sola vez por
# contenedor y se conserva en el volumen /app/vectorstore, de modo que las 42
# llamadas de embeddings se pagan una vez y no en cada `docker compose up`.
# Si ya hay índice, o si no hay clave con la que generarlo, se arranca directo:
# /salud responde igual y el servicio sigue siendo utilizable.
set -e

if [ -n "${GEMINI_API_KEY}" ] && [ ! -f /app/vectorstore/chroma.sqlite3 ]; then
    echo "Indice no encontrado: indexando el corpus del hotel..."
    python src/indexar_corpus.py || echo "Aviso: no se pudo indexar; el servicio arranca sin indice."
fi

# exec: uvicorn queda como proceso 1 y recibe la señal de parada de Docker.
exec "$@"
