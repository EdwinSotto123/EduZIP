# Coordinator Agent

Agente orquestador que coordina todos los agentes especializados para generar cursos completos.

## Uso

El coordinator se puede usar de dos formas:

### 1. Como módulo importable

```python
from coordinator.coordinator_agent import generate_course

result = await generate_course(
    tema="El Sistema Solar",
    edad=10,
    session_id="session123"
)
```

### 2. Integrándolo con el Cloud Function de WhatsApp

Ver `cloud-function/main.py` para ejemplo de integración.

## Variables de Entorno Requeridas

```bash
PROJECT_ID=simplia-465814
REGION=us-central1
BUCKET_NAME=mi-bucket-eduzip

# URLs de los agentes remotos
AGENT_STRUCTURE_URL=https://agent-structure-xxx.run.app
AGENT_IMAGE_URL=https://agent-image-xxx.run.app
AGENT_CONTENT_URL=https://agent-content-xxx.run.app
AGENT_QUIZ_URL=https://agent-quiz-xxx.run.app
```

## Flujo de Orquestación

1. **agent-structure**: Genera estructura con 3-5 subtemas
2. **Para cada subtema**:
   - **agent-image**: Genera 2-3 imágenes educativas
   - **agent-content**: Genera contenido HTML
   - **agent-quiz**: Genera quiz de 10 preguntas
3. **Resultado**: Estructura completa con todos los recursos generados

