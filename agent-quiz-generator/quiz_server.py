"""
Servidor A2A para agent-quiz-generator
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


class QuizGeneratorAgent:
    """Agente que genera quizzes de 10 preguntas"""
    
    def __init__(self):
        self.client = genai.Client(vertexai=True, project=PROJECT_ID, location=REGION)
    
    def generate_quiz(self, tema: str, subtema: dict, edad: int):
        """Genera quiz HTML con 10 preguntas"""
        logger.info(f"📝 Generando quiz para '{subtema['titulo']}'")
        
        prompt = f"""
Genera un quiz HTML de 10 preguntas para niños de {edad} años.

Tema: {tema}
Subtema: {subtema['titulo']}

Requisitos:
- Exactamente 10 preguntas con emoji
- 4 opciones por pregunta
- Feedback educativo detallado
- Sistema de tracking implementado

Responde SOLO con el HTML completo entre ```html y ```.
"""
        
        config = types.GenerateContentConfig(temperature=0.7, max_output_tokens=65536)
        
        response = self.client.models.generate_content(
            model="gemini-2.5-flash",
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
        
        logger.info(f"✓ Quiz HTML generado ({len(html)} chars)")
        return html


quiz_agent = QuizGeneratorAgent()


def handle_task(task_request: TaskRequest):
    """Handler para procesar tareas"""
    metadata = task_request.metadata or {}
    
    tema = metadata.get("tema", "")
    subtema = metadata.get("subtema", {})
    edad = metadata.get("edad", 10)
    
    html = quiz_agent.generate_quiz(tema, subtema, edad)
    
    return {"quiz_html": html}


agent_card = AgentCard(
    name="quiz-agent",
    description="Genera quizzes interactivos de 10 preguntas",
    url=os.getenv("SERVICE_URL", "http://localhost:8080"),
    capabilities=["generate_quiz", "educational_assessment"],
    version="1.0.0"
)

server = A2AServer(agent_card=agent_card, task_handler=handle_task, port=PORT)

if __name__ == "__main__":
    logger.info("🚀 Starting Quiz Generator Agent A2A Server")
    server.run()

