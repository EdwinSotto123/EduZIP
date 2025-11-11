"""
Servidor A2A para agent-structure-course
Cloud Run service
"""
import os
import sys
import json
import logging

# Agregar path para importar common
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from common.a2a_server import A2AServer
from common.types import AgentCard, TaskRequest
from google import genai
from google.genai import types

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

PROJECT_ID = os.getenv("PROJECT_ID", "simplia-465814")
REGION = os.getenv("REGION", "us-central1")
PORT = int(os.getenv("PORT", 8080))


class StructureAgent:
    """Agente que genera la estructura del curso"""
    
    def __init__(self):
        self.client = genai.Client(
            vertexai=True,
            project=PROJECT_ID,
            location=REGION
        )
    
    def generate_structure(self, tema: str, edad: int):
        """Genera la estructura completa del curso"""
        logger.info(f"📋 Generando estructura para '{tema}' (edad: {edad})")
        
        prompt = f"""
Eres un experto en educación para niños de {edad} años.

Tema principal: {tema}

Analiza este tema y crea una estructura de curso MUY DETALLADA que incluya:
1. División en subtemas lógicos y progresivos
2. Para cada subtema, especifica EXACTAMENTE qué imágenes educativas se necesitan
3. Genera descripciones EXHAUSTIVAS en español de cada imagen
4. Genera prompts ULTRA ESPECÍFICOS en ESPAÑOL para el modelo de generación de imágenes

Responde SOLO con un JSON en este formato:

```json
{{
  "tema_principal": "{tema}",
  "descripcion_general": "descripción breve del curso completo",
  "edad_objetivo": {edad},
  "subtemas": [
    {{
      "id": 1,
      "titulo": "Título del subtema",
      "descripcion": "Qué aprenderán en este subtema",
      "conceptos_clave": ["concepto1", "concepto2"],
      "imagenes_necesarias": [
        {{
          "id": "img_1_1",
          "descripcion_detallada_es": "Descripción EXHAUSTIVA en español",
          "prompt_generacion": "Ilustración educativa para niños de {edad} años: [DESCRIPCIÓN]. Estilo colorido, cartoon, simple",
          "uso": "Para explicar el concepto X"
        }}
      ]
    }}
  ]
}}
```

REQUISITOS:
- Genera entre 3-5 subtemas
- Cada subtema debe tener 2-3 imágenes educativas
- Todas las descripciones en español deben ser EXHAUSTIVAS

Responde SOLO con el JSON, sin texto adicional.
"""
        
        config = types.GenerateContentConfig(
            temperature=0.8,
            max_output_tokens=65536,
        )
        
        response = self.client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=config
        )
        
        # Extraer JSON
        text = response.text
        if "```json" in text:
            start = text.find("```json") + 7
            end = text.find("```", start)
            json_text = text[start:end].strip()
        else:
            json_text = text.strip()
        
        estructura = json.loads(json_text)
        logger.info(f"✓ Estructura generada: {len(estructura['subtemas'])} subtemas")
        
        return estructura


# Crear instancia del agente
structure_agent = StructureAgent()


def handle_task(task_request: TaskRequest):
    """Handler para procesar tareas"""
    
    # Extraer parámetros del mensaje
    message = task_request.message
    metadata = task_request.metadata or {}
    
    tema = metadata.get("tema", message)
    edad = metadata.get("edad", 10)
    
    # Generar estructura
    estructura = structure_agent.generate_structure(tema, edad)
    
    return {
        "estructura": estructura,
        "subtemas_count": len(estructura.get("subtemas", []))
    }


# Configurar AgentCard
agent_card = AgentCard(
    name="structure-agent",
    description="Genera la estructura del curso con subtemas e imágenes necesarias",
    url=os.getenv("SERVICE_URL", "http://localhost:8080"),
    capabilities=[
        "generate_structure",
        "analyze_topic",
        "create_subtemas"
    ],
    version="1.0.0"
)

# Crear servidor A2A
server = A2AServer(
    agent_card=agent_card,
    task_handler=handle_task,
    port=PORT
)


if __name__ == "__main__":
    logger.info("🚀 Starting Structure Agent A2A Server")
    server.run()

