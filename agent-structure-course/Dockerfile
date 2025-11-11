FROM python:3.11-slim

WORKDIR /app

# Copiar requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar common y el agente
COPY ../common /app/common
COPY . /app/agent-structure-course

# Setear PYTHONPATH
ENV PYTHONPATH=/app

# Puerto para Cloud Run
ENV PORT=8080
EXPOSE 8080

# Ejecutar servidor A2A
CMD ["python", "agent-structure-course/structure_server.py"]
