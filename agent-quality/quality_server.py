"""
Servidor A2A para agent-quality
Cloud Run service
"""
import os
import sys
import logging

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from common.a2a_server import A2AServer
from common.types import AgentCard, TaskRequest
from google import genai

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

PROJECT_ID = os.getenv("PROJECT_ID", "simplia-465814")
REGION = os.getenv("REGION", "us-central1")
PORT = int(os.getenv("PORT", 8080))


class QualityAgent:
    """Agente que valida la calidad del contenido generado"""
    
    def __init__(self):
        self.client = genai.Client(vertexai=True, project=PROJECT_ID, location=REGION)
    
    def validate_quality(self, estructura: dict, subtemas: list, juegos: dict):
        """Valida la calidad del curso generado"""
        logger.info(f"✅ Validando calidad del curso")
        
        score = 100
        issues = []
        recommendations = []
        
        # Validación 1: Estructura
        if not subtemas:
            score -= 30
            issues.append("No hay subtemas generados")
        elif len(subtemas) < 3:
            score -= 10
            issues.append("Menos de 3 subtemas (recomendado: 3-5)")
            recommendations.append("Agregar más subtemas para mejor cobertura")
        
        # Validación 2: Imágenes
        total_imagenes = sum(len(s.get("imagenes", [])) for s in subtemas)
        if total_imagenes == 0:
            score -= 20
            issues.append("No hay imágenes generadas")
        elif total_imagenes < len(subtemas) * 2:
            score -= 5
            issues.append(f"Pocas imágenes ({total_imagenes}), recomendado: {len(subtemas) * 2}")
            recommendations.append("Generar más imágenes por subtema")
        
        # Validación 3: Contenido
        subtemas_sin_contenido = sum(1 for s in subtemas if not s.get("contenido"))
        if subtemas_sin_contenido > 0:
            score -= 15
            issues.append(f"{subtemas_sin_contenido} subtemas sin contenido HTML")
        
        # Validación 4: Quizzes
        subtemas_sin_quiz = sum(1 for s in subtemas if not s.get("quiz"))
        if subtemas_sin_quiz > 0:
            score -= 10
            issues.append(f"{subtemas_sin_quiz} subtemas sin quiz")
        
        # Validación 5: Conceptos clave
        for i, subtema_data in enumerate(subtemas, 1):
            subtema = subtema_data.get("subtema", {})
            conceptos = subtema.get("conceptos_clave", [])
            if len(conceptos) < 2:
                score -= 5
                issues.append(f"Subtema {i} tiene pocos conceptos clave")
        
        needs_refactor = score < 80
        
        if score >= 90:
            quality_level = "Excelente"
        elif score >= 80:
            quality_level = "Bueno"
        elif score >= 70:
            quality_level = "Aceptable"
        else:
            quality_level = "Necesita mejoras"
        
        logger.info(f"✓ Score de calidad: {score}/100 - {quality_level}")
        logger.info(f"  Issues encontrados: {len(issues)}")
        logger.info(f"  Necesita refactor: {needs_refactor}")
        
        return {
            "score": score,
            "quality_level": quality_level,
            "needs_refactor": needs_refactor,
            "issues": issues,
            "recommendations": recommendations,
            "metrics": {
                "total_subtemas": len(subtemas),
                "total_imagenes": total_imagenes,
                "subtemas_completos": len(subtemas) - subtemas_sin_contenido
            }
        }


quality_agent = QualityAgent()


def handle_task(task_request: TaskRequest):
    """Handler para procesar tareas"""
    metadata = task_request.metadata or {}
    
    estructura = metadata.get("estructura", {})
    subtemas = metadata.get("subtemas", [])
    juegos = metadata.get("juegos", {})
    
    quality_report = quality_agent.validate_quality(estructura, subtemas, juegos)
    
    return quality_report


agent_card = AgentCard(
    name="quality-agent",
    description="Valida la calidad del contenido generado contra estándares",
    url=os.getenv("SERVICE_URL", "http://localhost:8080"),
    capabilities=[
        "validate_quality",
        "check_completeness",
        "generate_quality_report"
    ],
    version="1.0.0"
)

server = A2AServer(agent_card=agent_card, task_handler=handle_task, port=PORT)

if __name__ == "__main__":
    logger.info("🚀 Starting Quality Agent A2A Server")
    server.run()

