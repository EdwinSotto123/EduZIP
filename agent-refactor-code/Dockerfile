FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY ../common /app/common
COPY . /app/agent-refactor-code
ENV PYTHONPATH=/app
ENV PORT=8080
EXPOSE 8080
CMD ["python", "agent-refactor-code/refactor_server.py"]
