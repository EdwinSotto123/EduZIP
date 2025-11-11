"""
Servidor A2A para agent-refactor-code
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


class RefactorAgent:
    """Agente que refactoriza contenido según templates y reporte de calidad"""
    
    def __init__(self):
        self.client = genai.Client(vertexai=True, project=PROJECT_ID, location=REGION)
    
    def refactor_content(self, quality_report: dict, subtemas: list):
        """Refactoriza contenido basándose en reporte de calidad"""
        logger.info(f"🔧 Refactorizando contenido")
        logger.info(f"  Quality score: {quality_report.get('score', 0)}/100")
        logger.info(f"  Issues: {len(quality_report.get('issues', []))}")
        
        files_refactored = 0
        refactor_actions = []
        
        # Analizar issues del quality report
        issues = quality_report.get("issues", [])
        
        for issue in issues:
            if "sin contenido HTML" in issue:
                # Regenerar contenido faltante
                refactor_actions.append({
                    "action": "regenerate_content",
                    "reason": issue,
                    "status": "pending"
                })
                files_refactored += 1
            
            elif "sin quiz" in issue:
                # Regenerar quiz faltante
                refactor_actions.append({
                    "action": "regenerate_quiz",
                    "reason": issue,
                    "status": "pending"
                })
                files_refactored += 1
            
            elif "Pocas imágenes" in issue:
                # Generar imágenes adicionales
                refactor_actions.append({
                    "action": "generate_more_images",
                    "reason": issue,
                    "status": "pending"
                })
                files_refactored += 1
            
            elif "pocos conceptos clave" in issue:
                # Mejorar conceptos clave
                refactor_actions.append({
                    "action": "enhance_concepts",
                    "reason": issue,
                    "status": "pending"
                })
        
        # Usar Gemini para generar recomendaciones de mejora
        if issues:
            prompt = f"""
Eres un experto en calidad de contenido educativo.

Analiza estos problemas de calidad encontrados:
{chr(10).join('- ' + issue for issue in issues)}

Genera recomendaciones específicas de mejora para cada problema.

Responde en formato JSON:
{{
  "recommendations": [
    {{
      "issue": "problema específico",
      "solution": "solución detallada",
      "priority": "alta|media|baja"
    }}
  ]
}}
"""
            
            config = types.GenerateContentConfig(temperature=0.7, max_output_tokens=2048)
            
            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=config
            )
            
            # Extraer JSON de recomendaciones
            text = response.text
            if "```json" in text:
                start = text.find("```json") + 7
                end = text.find("```", start)
                json_text = text[start:end].strip()
            else:
                json_text = text.strip()
            
            try:
                import json
                recommendations_data = json.loads(json_text)
                refactor_actions.extend([
                    {
                        "action": "apply_recommendation",
                        "reason": rec["issue"],
                        "solution": rec["solution"],
                        "priority": rec["priority"],
                        "status": "recommended"
                    }
                    for rec in recommendations_data.get("recommendations", [])
                ])
            except:
                logger.warning("No se pudieron parsear recomendaciones de Gemini")
        
        logger.info(f"✓ {files_refactored} archivos necesitan refactor")
        logger.info(f"  Total de acciones: {len(refactor_actions)}")
        
        return {
            "files_refactored": files_refactored,
            "status": "completed",
            "refactor_actions": refactor_actions,
            "summary": {
                "total_actions": len(refactor_actions),
                "high_priority": sum(1 for a in refactor_actions if a.get("priority") == "alta"),
                "recommendations_count": len([a for a in refactor_actions if a.get("action") == "apply_recommendation"])
            }
        }


refactor_agent = RefactorAgent()


def handle_task(task_request: TaskRequest):
    """Handler para procesar tareas"""
    metadata = task_request.metadata or {}
    
    quality_report = metadata.get("quality_report", {})
    subtemas = metadata.get("subtemas", [])
    
    refactor_result = refactor_agent.refactor_content(quality_report, subtemas)
    
    return refactor_result


agent_card = AgentCard(
    name="refactor-agent",
    description="Refactoriza contenido según templates y reporte de calidad",
    url=os.getenv("SERVICE_URL", "http://localhost:8080"),
    capabilities=[
        "refactor_content",
        "apply_recommendations",
        "improve_quality"
    ],
    version="1.0.0"
)

server = A2AServer(agent_card=agent_card, task_handler=handle_task, port=PORT)

if __name__ == "__main__":
    logger.info("🚀 Starting Refactor Agent A2A Server")
    server.run()

