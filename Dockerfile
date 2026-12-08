# Imagen del servicio HTTP del Hotel Amaru (U3.3-02).
# Se construye desde la raíz del repositorio: docker build -t hotel-amaru/api:0.1 .
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Primero lo que decide qué librerías se instalan, para no reinstalarlas en
# cada cambio de código.
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Después el código: el servicio y lo que reutiliza de la unidad 2 (src/) y el
# corpus del hotel (datos/), que es lo que respalda cada respuesta.
COPY servicio/ servicio/
COPY src/ src/
COPY datos/ datos/
COPY arranque.sh .

# Un usuario sin privilegios y una carpeta de índice que ese usuario pueda
# escribir: el volumen nombrado hereda dueño y permisos de este directorio.
RUN useradd --create-home --uid 10001 app \
    && mkdir -p /app/vectorstore \
    && chmod +x /app/arranque.sh \
    && chown -R app:app /app

USER app

EXPOSE 8000

HEALTHCHECK --interval=5s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/salud')"

ENTRYPOINT ["/app/arranque.sh"]
CMD ["uvicorn", "servicio.main:app", "--host", "0.0.0.0", "--port", "8000"]
