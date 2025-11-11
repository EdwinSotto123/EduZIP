"""
Servidor A2A para agent-game-generator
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


class GameGeneratorAgent:
    """Agente que genera juegos educativos interactivos"""
    
    def __init__(self):
        self.client = genai.Client(vertexai=True, project=PROJECT_ID, location=REGION)
    
    def generate_games(self, tema: str, edad: int, estructura: dict):
        """Genera juegos interactivos basados en el tema"""
        logger.info(f"🎮 Generando juegos para '{tema}' (edad: {edad})")
        
        subtemas = estructura.get("subtemas", [])
        
        prompt = f"""
Eres un experto en diseño de juegos educativos para niños de {edad} años.

Tema: {tema}
Subtemas del curso: {', '.join([s['titulo'] for s in subtemas[:3]])}

Genera 2 juegos educativos interactivos en HTML:

1. MEMORAMA (Memory Card Game)
   - 12 cartas (6 pares)
   - Relacionados con los conceptos del tema
   - Sistema de puntuación
   - Timer

2. QUIZ RÁPIDO (Speed Quiz)
   - 5 preguntas rápidas
   - Opciones múltiples
   - Contador de tiempo
   - Puntos por velocidad

Genera el HTML completo para ambos juegos en un solo archivo HTML.
Incluye:
- CSS interno (diseño colorido y atractivo)
- JavaScript para lógica del juego
- Sistema de puntuación
- Botones para reiniciar

Responde SOLO con el HTML entre ```html y ```.
"""
        
        config = types.GenerateContentConfig(temperature=0.8, max_output_tokens=65536)
        
        response = self.client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=config
        )
        
        # Extraer HTML
        text = response.text
        if "```html" in text:
            start = text.find("```html") + 7
            end = text.find("```", start)
            html = text[start:end].strip()
        else:
            html = text.strip()
        
        logger.info(f"✓ Juegos generados ({len(html)} chars)")
        
        return {
            "juegos": [
                {
                    "tipo": "memorama",
                    "titulo": f"Memorama - {tema}",
                    "descripcion": "Encuentra los pares de conceptos",
                    "html_incluido": True
                },
                {
                    "tipo": "quiz_rapido",
                    "titulo": f"Quiz Rápido - {tema}",
                    "descripcion": "Responde lo más rápido posible",
                    "html_incluido": True
                }
            ],
            "juegos_html": html
        }


game_agent = GameGeneratorAgent()


def handle_task(task_request: TaskRequest):
    """Handler para procesar tareas"""
    metadata = task_request.metadata or {}
    
    tema = metadata.get("tema", "")
    edad = metadata.get("edad", 10)
    estructura = metadata.get("estructura", {})
    
    games = game_agent.generate_games(tema, edad, estructura)
    
    return games


agent_card = AgentCard(
    name="game-agent",
    description="Genera juegos educativos interactivos (memorama, quiz rápido)",
    url=os.getenv("SERVICE_URL", "http://localhost:8080"),
    capabilities=[
        "generate_memory_game",
        "generate_speed_quiz",
        "interactive_games"
    ],
    version="1.0.0"
)

server = A2AServer(agent_card=agent_card, task_handler=handle_task, port=PORT)

if __name__ == "__main__":
    logger.info("🚀 Starting Game Generator Agent A2A Server")
    server.run()

