"""
agent-quality - CLOUD FUNCTION
Agente especializado en validar la calidad del contenido generado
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


class QualityAgent:
    """Agente que valida calidad del contenido"""
    
    def __init__(self):
        self.client = genai.Client(vertexai=True, project=PROJECT_ID, location=REGION)
    
    def validate_quality(self, estructura: dict, subtemas: list, juegos: dict):
        """Valida la calidad del curso generado"""
        logger.info(f"✅ QUALITY AGENT: Validando calidad del curso")
        
        score = 100
        issues = []
        
        # Validaciones básicas
        if not subtemas:
            score -= 30
            issues.append("No hay subtemas generados")
        
        if len(subtemas) < 3:
            score -= 10
            issues.append("Menos de 3 subtemas")
        
        # TODO: Implementar validaciones detalladas contra templates
        
        needs_refactor = score < 80
        
        logger.info(f"✓ Score de calidad: {score}/100")
        
        return {
            "score": score,
            "needs_refactor": needs_refactor,
            "issues": issues
        }


@functions_framework.http
def agent_quality(request: Request):
    if request.method == 'GET':
        return {"agent": "quality", "status": "healthy"}, 200
    
    if request.method == 'POST':
        try:
            data = request.get_json()
            agent = QualityAgent()
            result = agent.validate_quality(
                data.get("estructura", {}),
                data.get("subtemas", []),
                data.get("juegos", {})
            )
            return result, 200
        except Exception as e:
            logger.error(f"Error: {e}")
            return {"error": str(e)}, 500
    
    return {"error": "Method not allowed"}, 405
