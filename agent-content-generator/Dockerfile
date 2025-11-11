FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY ../common /app/common
COPY . /app/agent-content-generator
ENV PYTHONPATH=/app
ENV PORT=8080
EXPOSE 8080
CMD ["python", "agent-content-generator/content_server.py"]
