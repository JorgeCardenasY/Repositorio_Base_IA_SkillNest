# Imagen de la interfaz del Hotel Amaru (U3.3-05).
# Se construye desde esta carpeta: docker build -t hotel-amaru/interfaz:0.1 interfaz/
FROM python:3.11-slim

WORKDIR /app

# Las tres librerías de la interfaz, con versión fija, antes de copiar el código.
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY main.py interfaz/main.py

RUN useradd --create-home --uid 10002 app \
    && chown -R app:app /app

USER app

EXPOSE 8000

HEALTHCHECK --interval=5s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/salud')"

CMD ["uvicorn", "interfaz.main:app", "--host", "0.0.0.0", "--port", "8000"]
