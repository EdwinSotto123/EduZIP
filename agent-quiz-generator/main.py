"""
agent-quiz-generator - CLOUD FUNCTION
Agente especializado en generar quizzes interactivos
"""

import os
import logging
import functions_framework
from flask import Request
from google import genai
from google.genai import types

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

PROJECT_ID = os.getenv("PROJECT_ID", "simplia-465814")
REGION = os.getenv("REGION", "us-central1")


class QuizGeneratorAgent:
    """Agente que genera quizzes de 10 preguntas"""
    
    def __init__(self):
        self.client = genai.Client(vertexai=True, project=PROJECT_ID, location=REGION)
    
    def generate_quiz(self, tema: str, subtema: dict, edad: int):
        """Genera quiz HTML con 10 preguntas"""
        logger.info(f"📝 QUIZ AGENT: Generando quiz para '{subtema['titulo']}'")
        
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
        
        # Extraer HTML
        text = response.text
        if "```html" in text:
            start = text.find("```html") + 7
            end = text.find("```", start)
            html = text[start:end].strip()
        else:
            html = text.strip()
        
        logger.info(f"✓ Quiz HTML generado ({len(html)} chars)")
        
        return {"quiz_html": html}


@functions_framework.http
def agent_quiz(request: Request):
    if request.method == 'GET':
        return {"agent": "quiz-generator", "status": "healthy"}, 200
    
    if request.method == 'POST':
        try:
            data = request.get_json()
            agent = QuizGeneratorAgent()
            result = agent.generate_quiz(
                data.get("tema"),
                data.get("subtema"),
                data.get("edad", 10)
            )
            return result, 200
        except Exception as e:
            logger.error(f"Error: {e}")
            return {"error": str(e)}, 500
    
    return {"error": "Method not allowed"}, 405
