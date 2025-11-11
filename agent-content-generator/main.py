"""
agent-content-generator - CLOUD FUNCTION
Agente especializado en generar contenido HTML educativo usando Gemini Pro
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


class ContentGeneratorAgent:
    """Agente que genera contenido HTML educativo"""
    
    def __init__(self):
        self.client = genai.Client(vertexai=True, project=PROJECT_ID, location=REGION)
    
    def generate_content(self, tema: str, subtema: dict, imagenes: list, edad: int):
        """Genera contenido HTML con imágenes integradas"""
        logger.info(f"📝 CONTENT AGENT: Generando contenido para '{subtema['titulo']}'")
        
        # Preparar info de imágenes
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
        
        # Extraer HTML
        text = response.text
        if "```html" in text:
            start = text.find("```html") + 7
            end = text.find("```", start)
            html = text[start:end].strip()
        else:
            html = text.strip()
        
        logger.info(f"✓ Contenido HTML generado ({len(html)} chars)")
        
        return {"contenido_html": html}


@functions_framework.http
def agent_content(request: Request):
    if request.method == 'GET':
        return {"agent": "content-generator", "status": "healthy", "model": "gemini-2.5-pro"}, 200
    
    if request.method == 'POST':
        try:
            data = request.get_json()
            agent = ContentGeneratorAgent()
            result = agent.generate_content(
                data.get("tema"),
                data.get("subtema"),
                data.get("imagenes", []),
                data.get("edad", 10)
            )
            return result, 200
        except Exception as e:
            logger.error(f"Error: {e}")
            return {"error": str(e)}, 500
    
    return {"error": "Method not allowed"}, 405
