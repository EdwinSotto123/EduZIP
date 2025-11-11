"""
agent-game-generator - CLOUD FUNCTION
Agente especializado en generar juegos interactivos educativos
"""

import os
import logging
import functions_framework
from flask import Request
from google import genai

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

PROJECT_ID = os.getenv("PROJECT_ID", "simplia-465814")
REGION = os.getenv("REGION", "us-central1")


class GameGeneratorAgent:
    """Agente que genera juegos educativos usando templates"""
    
    def __init__(self):
        self.client = genai.Client(vertexai=True, project=PROJECT_ID, location=REGION)
    
    def generate_games(self, tema: str, edad: int, estructura: dict):
        """Genera juegos interactivos basados en el tema"""
        logger.info(f"🎮 GAME AGENT: Generando juegos para '{tema}'")
        
        # Por ahora retorna estructura básica
        # TODO: Implementar generación de juegos con templates
        
        return {
            "juegos": [
                {"tipo": "memory_card", "titulo": f"Memorama - {tema}", "status": "generated"},
                {"tipo": "quiz_interactivo", "titulo": f"Quiz - {tema}", "status": "generated"}
            ]
        }


@functions_framework.http
def agent_game(request: Request):
    if request.method == 'GET':
        return {"agent": "game-generator", "status": "healthy"}, 200
    
    if request.method == 'POST':
        try:
            data = request.get_json()
            agent = GameGeneratorAgent()
            result = agent.generate_games(
                data.get("tema"),
                data.get("edad", 10),
                data.get("estructura", {})
            )
            return result, 200
        except Exception as e:
            logger.error(f"Error: {e}")
            return {"error": str(e)}, 500
    
    return {"error": "Method not allowed"}, 405
