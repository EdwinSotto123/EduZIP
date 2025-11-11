"""
Agente Coordinador para EduZIP
Orquesta todos los agentes remotos para generar cursos completos
"""
import os
import sys
import uuid
import logging
import asyncio
from typing import Dict, List, Any

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from common.a2a_client import A2AClient
from common.types import TaskRequest, TaskState
from google.cloud import storage

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

PROJECT_ID = os.getenv("PROJECT_ID", "simplia-465814")
REGION = os.getenv("REGION", "us-central1")
BUCKET_NAME = os.getenv("BUCKET_NAME", "mi-bucket-eduzip")


class CoordinatorAgent:
    """
    Agente coordinador que orquesta la generación de cursos
    usando múltiples agentes especializados
    """
    
    def __init__(self):
        self.storage_client = storage.Client(project=PROJECT_ID)
        
        # URLs de los agentes remotos (se configuran como env vars)
        self.agent_urls = {
            "structure": os.getenv("AGENT_STRUCTURE_URL", ""),
            "image": os.getenv("AGENT_IMAGE_URL", ""),
            "content": os.getenv("AGENT_CONTENT_URL", ""),
            "quiz": os.getenv("AGENT_QUIZ_URL", ""),
        }
        
        # Crear clientes A2A para cada agente
        self.clients: Dict[str, A2AClient] = {}
        for name, url in self.agent_urls.items():
            if url:
                self.clients[name] = A2AClient(url, timeout=300)
                logger.info(f"✓ Cliente A2A configurado para {name}: {url}")
            else:
                logger.warning(f"⚠️  URL no configurada para agente {name}")
    
    async def orchestrate_course_generation(
        self,
        tema: str,
        edad: int,
        session_id: str
    ) -> Dict[str, Any]:
        """
        Orquesta la generación del curso completo
        
        Flujo:
        1. agent-structure → Genera estructura con subtemas
        2. Para cada subtema:
           - agent-image → Genera imágenes
           - agent-content → Genera contenido HTML
           - agent-quiz → Genera quiz
        3. Crea ZIP y sube a GCS
        """
        
        logger.info(f"🎯 COORDINATOR: Iniciando generación de curso")
        logger.info(f"  Tema: {tema}")
        logger.info(f"  Edad: {edad}")
        logger.info(f"  Session: {session_id}")
        
        workflow_state = {
            "session_id": session_id,
            "tema": tema,
            "edad": edad,
            "status": "started",
            "steps": []
        }
        
        try:
            # ====================================================================
            # PASO 1: Generar estructura del curso
            # ====================================================================
            logger.info("\n" + "="*70)
            logger.info("PASO 1: Generando estructura del curso")
            logger.info("="*70)
            
            if "structure" not in self.clients:
                raise Exception("Agent structure no configurado")
            
            structure_response = await self.clients["structure"].send_task(
                TaskRequest(
                    task_id=str(uuid.uuid4()),
                    session_id=session_id,
                    message=f"Genera estructura para: {tema}",
                    metadata={"tema": tema, "edad": edad}
                )
            )
            
            if structure_response.state != TaskState.COMPLETED:
                raise Exception(f"Error generando estructura: {structure_response.error}")
            
            estructura = structure_response.result["estructura"]
            subtemas = estructura.get("subtemas", [])
            
            logger.info(f"✓ Estructura generada: {len(subtemas)} subtemas")
            workflow_state["steps"].append({
                "agent": "structure",
                "status": "completed",
                "subtemas_count": len(subtemas)
            })
            
            # ====================================================================
            # PASO 2-4: Procesar cada subtema
            # ====================================================================
            logger.info("\n" + "="*70)
            logger.info(f"PASO 2-4: Procesando {len(subtemas)} subtemas")
            logger.info("="*70)
            
            subtemas_procesados = []
            
            for i, subtema in enumerate(subtemas, 1):
                logger.info(f"\n📚 SUBTEMA {i}/{len(subtemas)}: {subtema['titulo']}")
                
                subtema_result = {
                    "subtema": subtema,
                    "imagenes": [],
                    "contenido": None,
                    "quiz": None
                }
                
                # 2a. Generar imágenes
                if "image" in self.clients and subtema.get("imagenes_necesarias"):
                    logger.info(f"  🎨 Generando imágenes...")
                    
                    image_response = await self.clients["image"].send_task(
                        TaskRequest(
                            task_id=str(uuid.uuid4()),
                            session_id=session_id,
                            message=f"Genera imágenes para subtema: {subtema['titulo']}",
                            metadata={
                                "subtema_id": subtema["id"],
                                "imagenes_spec": subtema.get("imagenes_necesarias", [])
                            }
                        )
                    )
                    
                    if image_response.state == TaskState.COMPLETED:
                        subtema_result["imagenes"] = image_response.result.get("imagenes", [])
                        logger.info(f"    ✓ {len(subtema_result['imagenes'])} imágenes generadas")
                
                # 2b. Generar contenido HTML
                if "content" in self.clients:
                    logger.info(f"  📝 Generando contenido...")
                    
                    content_response = await self.clients["content"].send_task(
                        TaskRequest(
                            task_id=str(uuid.uuid4()),
                            session_id=session_id,
                            message=f"Genera contenido para: {subtema['titulo']}",
                            metadata={
                                "tema": tema,
                                "subtema": subtema,
                                "imagenes": subtema_result["imagenes"],
                                "edad": edad
                            }
                        )
                    )
                    
                    if content_response.state == TaskState.COMPLETED:
                        subtema_result["contenido"] = content_response.result.get("contenido_html")
                        logger.info(f"    ✓ Contenido generado")
                
                # 2c. Generar quiz
                if "quiz" in self.clients:
                    logger.info(f"  📝 Generando quiz...")
                    
                    quiz_response = await self.clients["quiz"].send_task(
                        TaskRequest(
                            task_id=str(uuid.uuid4()),
                            session_id=session_id,
                            message=f"Genera quiz para: {subtema['titulo']}",
                            metadata={
                                "tema": tema,
                                "subtema": subtema,
                                "edad": edad
                            }
                        )
                    )
                    
                    if quiz_response.state == TaskState.COMPLETED:
                        subtema_result["quiz"] = quiz_response.result.get("quiz_html")
                        logger.info(f"    ✓ Quiz generado")
                
                subtemas_procesados.append(subtema_result)
            
            # ====================================================================
            # PASO FINAL: Preparar respuesta
            # ====================================================================
            logger.info("\n" + "="*70)
            logger.info("COORDINADOR: Generación completada")
            logger.info("="*70)
            
            total_imagenes = sum(len(s.get("imagenes", [])) for s in subtemas_procesados)
            
            workflow_state["status"] = "completed"
            workflow_state["estructura"] = estructura
            workflow_state["subtemas_procesados"] = subtemas_procesados
            workflow_state["total_subtemas"] = len(subtemas)
            workflow_state["total_imagenes"] = total_imagenes
            
            logger.info(f"✅ Curso generado exitosamente")
            logger.info(f"  Subtemas: {len(subtemas)}")
            logger.info(f"  Imágenes: {total_imagenes}")
            
            return workflow_state
            
        except Exception as e:
            logger.error(f"❌ Error en coordinación: {e}", exc_info=True)
            workflow_state["status"] = "failed"
            workflow_state["error"] = str(e)
            raise
    
    async def health_check(self) -> Dict[str, Any]:
        """Verifica el estado de todos los agentes"""
        health_status = {
            "coordinator": "healthy",
            "agents": {}
        }
        
        for name, client in self.clients.items():
            is_healthy = await client.health_check()
            health_status["agents"][name] = "healthy" if is_healthy else "unhealthy"
        
        return health_status


# Función helper para uso desde otros módulos
async def generate_course(tema: str, edad: int, session_id: str) -> Dict[str, Any]:
    """Helper function para generar un curso"""
    coordinator = CoordinatorAgent()
    return await coordinator.orchestrate_course_generation(tema, edad, session_id)

