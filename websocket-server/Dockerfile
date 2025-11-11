FROM python:3.11-slim

WORKDIR /app

# Instalar dependencias
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar common y coordinator
COPY ../common /app/common
COPY ../coordinator /app/coordinator
COPY . /app/websocket-server

# Configurar Python path
ENV PYTHONPATH=/app
ENV PORT=8080

EXPOSE 8080

# Ejecutar websocket server
CMD ["python", "websocket-server/websocket_app.py"]

