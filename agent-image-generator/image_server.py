"""
Servidor A2A para agent-image-generator
Cloud Run service
"""
import os
import sys
import logging
import mimetypes
import base64

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from common.a2a_server import A2AServer
from common.types import AgentCard, TaskRequest
from google import genai
from google.genai import types
from google.cloud import storage

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

PROJECT_ID = os.getenv("PROJECT_ID", "simplia-465814")
REGION = os.getenv("REGION", "us-central1")
BUCKET_NAME = os.getenv("BUCKET_NAME", "mi-bucket-eduzip")
PORT = int(os.getenv("PORT", 8080))


class ImageGeneratorAgent:
    """Agente que genera imágenes educativas con IA"""
    
    def __init__(self):
        self.client = genai.Client(vertexai=True, project=PROJECT_ID, location=REGION)
        self.storage_client = storage.Client(project=PROJECT_ID)
    
    def generate_images(self, session_id: str, subtema_id: int, imagenes_spec: list):
        """Genera imágenes según especificaciones"""
        logger.info(f"🎨 Generando {len(imagenes_spec)} imágenes para subtema {subtema_id}")
        
        imagenes_generadas = []
        
        for i, img_spec in enumerate(imagenes_spec, 1):
            img_id = img_spec['id']
            prompt = img_spec['prompt_generacion']
            
            logger.info(f"  [{i}/{len(imagenes_spec)}] Generando {img_id}...")
            
            try:
                # Generar imagen con gemini-2.5-flash-image
                config = types.GenerateContentConfig(response_modalities=["IMAGE"])
                
                response = self.client.models.generate_content(
                    model="gemini-2.5-flash-image",
                    contents=prompt,
                    config=config
                )
                
                # Procesar y subir a GCS
                if response and response.candidates:
                    candidate = response.candidates[0]
                    if candidate.content and candidate.content.parts:
                        for part in candidate.content.parts:
                            if part.inline_data and part.inline_data.data:
                                data_buffer = part.inline_data.data
                                file_ext = mimetypes.guess_extension(part.inline_data.mime_type) or ".png"
                                
                                # Subir a GCS
                                blob_path = f"courses/{session_id}/subtema_{subtema_id:02d}/imagenes/{img_id}{file_ext}"
                                bucket = self.storage_client.bucket(BUCKET_NAME)
                                blob = bucket.blob(blob_path)
                                blob.upload_from_string(data_buffer, content_type=part.inline_data.mime_type)
                                blob.make_public()
                                
                                imagenes_generadas.append({
                                    'id': img_id,
                                    'filename': f"{img_id}{file_ext}",
                                    'url': blob.public_url,
                                    'descripcion': img_spec.get('descripcion_detallada_es', '')
                                })
                                
                                logger.info(f"    ✓ {img_id} generada y subida")
                                break
            
            except Exception as e:
                logger.error(f"    ✗ Error generando {img_id}: {e}")
        
        return imagenes_generadas


# Crear instancia del agente
image_agent = ImageGeneratorAgent()


def handle_task(task_request: TaskRequest):
    """Handler para procesar tareas"""
    metadata = task_request.metadata or {}
    
    session_id = task_request.session_id
    subtema_id = metadata.get("subtema_id", 1)
    imagenes_spec = metadata.get("imagenes_spec", [])
    
    # Generar imágenes
    imagenes = image_agent.generate_images(session_id, subtema_id, imagenes_spec)
    
    return {
        "imagenes": imagenes,
        "count": len(imagenes)
    }


# Configurar AgentCard
agent_card = AgentCard(
    name="image-agent",
    description="Genera imágenes educativas usando Gemini 2.5 Flash Image",
    url=os.getenv("SERVICE_URL", "http://localhost:8080"),
    capabilities=[
        "generate_images",
        "upload_to_gcs",
        "educational_illustrations"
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
    logger.info("🚀 Starting Image Generator Agent A2A Server")
    server.run()

