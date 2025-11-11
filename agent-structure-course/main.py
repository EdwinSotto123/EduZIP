"""
agent-structure-course - CLOUD FUNCTION
Agente especializado en generar la estructura del curso usando Gemini
Basado en ADK Single Agent Pattern
"""

import os
import json
import logging
import functions_framework
from flask import Request
from google import genai
from google.genai import types

# Configuración
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

PROJECT_ID = os.getenv("PROJECT_ID", "simplia-465814")
REGION = os.getenv("REGION", "us-central1")


class StructureAgent:
    """
    Agente que genera la estructura del curso con especificación de imágenes
    Usa Gemini para analizar el tema y crear subtemas lógicos
    """
    
    def __init__(self):
        self.client = genai.Client(
            vertexai=True,
            project=PROJECT_ID,
            location=REGION
        )
    
    def generate_structure(self, tema: str, edad: int):
        """
        Genera la estructura completa del curso
        """
        logger.info(f"📋 STRUCTURE AGENT: Generando estructura para '{tema}' (edad: {edad})")
        
        prompt = f"""
Eres un experto en educación para niños de {edad} años.

Tema principal: {tema}

Analiza este tema y crea una estructura de curso MUY DETALLADA que incluya:
1. División en subtemas lógicos y progresivos
2. Para cada subtema, especifica EXACTAMENTE qué imágenes educativas se necesitan
3. Genera descripciones EXHAUSTIVAS en español de cada imagen
4. Genera prompts ULTRA ESPECÍFICOS en ESPAÑOL para el modelo de generación de imágenes

Responde SOLO con un JSON en este formato:

```json
{{
  "tema_principal": "{tema}",
  "descripcion_general": "descripción breve del curso completo",
  "edad_objetivo": {edad},
  "requiere_imagenes": true,
  "duracion_total_minutos": 0,
  "subtemas": [
    {{
      "id": 1,
      "titulo": "Título del subtema",
      "descripcion": "Qué aprenderán en este subtema",
      "orden": 1,
      "duracion_minutos": 15,
      "conceptos_clave": ["concepto1", "concepto2"],
      "imagenes_necesarias": [
        {{
          "id": "img_1_1",
          "descripcion_detallada_es": "Descripción EXHAUSTIVA en español",
          "prompt_generacion": "Ilustración educativa para niños de {edad} años: [DESCRIPCIÓN DETALLADA]. Estilo: ilustración colorida, amigable, estilo cartoon, diseño simple y claro",
          "uso": "Para explicar el concepto X",
          "elementos_clave": ["elemento1", "elemento2"]
        }}
      ]
    }}
  ]
}}
```

REQUISITOS:
- Genera entre 3-5 subtemas
- Cada subtema debe tener 2-3 imágenes educativas
- Todas las descripciones en español deben ser EXHAUSTIVAS
- Las imágenes deben ser apropiadas para niños de {edad} años

Responde SOLO con el JSON, sin texto adicional.
"""
        
        config = types.GenerateContentConfig(
            temperature=0.8,
            max_output_tokens=65536,
        )
        
        response = self.client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=config
        )
        
        # Extraer JSON
        text = response.text
        if "```json" in text:
            start = text.find("```json") + 7
            end = text.find("```", start)
            json_text = text[start:end].strip()
        else:
            json_text = text.strip()
        
        estructura = json.loads(json_text)
        
        logger.info(f"✓ Estructura generada: {len(estructura['subtemas'])} subtemas")
        
        return estructura


# ============================================================================
# CLOUD FUNCTION ENDPOINT
# ============================================================================

@functions_framework.http
def agent_structure(request: Request):
    """
    Cloud Function HTTP endpoint para agent-structure
    """
    
    # Health check
    if request.method == 'GET':
        return {
            "agent": "structure-course",
            "status": "healthy",
            "version": "1.0.0-adk",
            "model": "gemini-2.5-flash"
        }, 200
    
    # Process request
    if request.method == 'POST':
        try:
            data = request.get_json()
            
            tema = data.get("tema")
            edad = data.get("edad", 10)
            
            if not tema:
                return {"error": "Missing tema"}, 400
            
            # Crear agente y generar estructura
            agent = StructureAgent()
            estructura = agent.generate_structure(tema, edad)
            
            return estructura, 200
            
        except Exception as e:
            logger.error(f"Error en agent-structure: {e}")
            import traceback
            traceback.print_exc()
            return {"error": str(e)}, 500
    
    return {"error": "Method not allowed"}, 405
