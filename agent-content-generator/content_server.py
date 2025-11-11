"""
Servidor A2A para agent-content-generator
Cloud Run service
"""
import os
import sys
import logging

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


class ContentGeneratorAgent:
    """Agente que genera contenido HTML educativo"""
    
    def __init__(self):
        self.client = genai.Client(vertexai=True, project=PROJECT_ID, location=REGION)
    
    def generate_content(self, tema: str, subtema: dict, imagenes: list, edad: int):
        """Genera contenido HTML con imágenes integradas"""
        logger.info(f"📝 Generando contenido para '{subtema['titulo']}'")
        
        imagenes_info = "\n\nIMÁGENES DISPONIBLES:\n"
        for img in imagenes:
            imagenes_info += f"- {img['filename']}: {img['descripcion']}\n"
        
        prompt = f"""
Genera contenido educativo HTML para niños de {edad} años.

Tema: {tema}
Subtema: {subtema['titulo']}
Conceptos: {', '.join(subtema.get('conceptos_clave', []))}
{imagenes_info}

Genera un HTML completo con:
- Header con gradiente morado-azul
- Mínimo 5 secciones educativas
- Imágenes integradas
- Diseño responsive
- Botón "Ir al Quiz" al final

Responde SOLO con el HTML entre ```html y ```.
"""
        
        config = types.GenerateContentConfig(temperature=0.7, max_output_tokens=65536)
        
        response = self.client.models.generate_content(
            model="gemini-2.5-pro",
            contents=prompt,
            config=config
        )
        
        text = response.text
        if "```html" in text:
            start = text.find("```html") + 7
            end = text.find("```", start)
            html = text[start:end].strip()
        else:
            html = text.strip()
        
        logger.info(f"✓ Contenido HTML generado ({len(html)} chars)")
        return html


content_agent = ContentGeneratorAgent()


def handle_task(task_request: TaskRequest):
    """Handler para procesar tareas"""
    metadata = task_request.metadata or {}
    
    tema = metadata.get("tema", "")
    subtema = metadata.get("subtema", {})
    imagenes = metadata.get("imagenes", [])
    edad = metadata.get("edad", 10)
    
    html = content_agent.generate_content(tema, subtema, imagenes, edad)
    
    return {"contenido_html": html}


agent_card = AgentCard(
    name="content-agent",
    description="Genera contenido HTML educativo usando Gemini Pro",
    url=os.getenv("SERVICE_URL", "http://localhost:8080"),
    capabilities=["generate_html", "educational_content"],
    version="1.0.0"
)

server = A2AServer(agent_card=agent_card, task_handler=handle_task, port=PORT)

if __name__ == "__main__":
    logger.info("🚀 Starting Content Generator Agent A2A Server")
    server.run()

