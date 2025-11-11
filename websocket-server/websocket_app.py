"""
WebSocket Server para EduZIP
Cloud Run service con soporte WebSocket y WhatsApp
"""
import os
import sys
import asyncio
import logging
from datetime import datetime
from flask import Flask, request, jsonify
from flask_socketio import SocketIO, emit, join_room, leave_room
from twilio.twiml.messaging_response import MessagingResponse
from twilio.rest import Client

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from coordinator.coordinator_agent import generate_course

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuración
PROJECT_ID = os.getenv("PROJECT_ID", "simplia-465814")
REGION = os.getenv("REGION", "us-central1")
BUCKET_NAME = os.getenv("BUCKET_NAME", "mi-bucket-eduzip")
PORT = int(os.getenv("PORT", 8080))

# Twilio
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_WHATSAPP_FROM = os.getenv("TWILIO_WHATSAPP_FROM")

# Flask + SocketIO
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv("SECRET_KEY", "eduzip-secret-key")
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Cliente Twilio
twilio_client = None
if TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN:
    twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

# Estado de sesiones activas
active_sessions = {}


def send_whatsapp(to_number: str, message: str):
    """Envía mensaje por WhatsApp usando Twilio"""
    if not twilio_client:
        logger.warning("Twilio client no configurado")
        return False
    
    try:
        message_obj = twilio_client.messages.create(
            from_=TWILIO_WHATSAPP_FROM,
            body=message,
            to=to_number
        )
        logger.info(f"✓ WhatsApp enviado a {to_number}: {message_obj.sid}")
        return True
    except Exception as e:
        logger.error(f"✗ Error enviando WhatsApp: {e}")
        return False


def extract_params_from_message(message: str):
    """Extrae tema y edad del mensaje de WhatsApp"""
    import re
    
    # Extraer edad
    edad_match = re.search(r'(?:edad|años?|years?)[:\s]+(\d+)', message, re.IGNORECASE)
    edad = int(edad_match.group(1)) if edad_match else 10
    
    # El tema es el mensaje limpio
    tema = re.sub(r'(?:edad|años?|years?)[:\s]+\d+', '', message, flags=re.IGNORECASE).strip()
    
    # Si el tema es muy corto, usar el mensaje completo
    if len(tema) < 5:
        tema = message
    
    return tema, edad


async def process_course_generation(session_id: str, tema: str, edad: int, from_number: str):
    """Procesa la generación del curso con WebSocket updates"""
    try:
        # Emit status update
        socketio.emit('generation_started', {
            'session_id': session_id,
            'tema': tema,
            'edad': edad,
            'timestamp': datetime.now().isoformat()
        }, room=session_id)
        
        # Notificar al usuario por WhatsApp
        send_whatsapp(
            from_number,
            f"🚀 Generando curso:\n'{tema}'\n\nEdad: {edad} años\n\n"
            f"Esto tomará 3-5 minutos. Te notificaré cuando esté listo... ⏳"
        )
        
        # Generar curso usando el coordinator
        logger.info(f"🎯 Iniciando generación de curso: {tema}")
        
        result = await generate_course(tema, edad, session_id)
        
        # Emit completion
        socketio.emit('generation_completed', {
            'session_id': session_id,
            'status': result['status'],
            'subtemas': result.get('total_subtemas', 0),
            'imagenes': result.get('total_imagenes', 0),
            'timestamp': datetime.now().isoformat()
        }, room=session_id)
        
        # TODO: Crear ZIP y subir a GCS
        # Por ahora retornamos la estructura
        zip_url = f"https://storage.googleapis.com/{BUCKET_NAME}/courses/{session_id}/curso.zip"
        
        # Enviar resultado por WhatsApp
        send_whatsapp(
            from_number,
            f"✅ ¡Curso generado!\n\n"
            f"📚 Tema: {tema}\n"
            f"📖 Subtemas: {result.get('total_subtemas', 0)}\n"
            f"🎨 Imágenes: {result.get('total_imagenes', 0)}\n\n"
            f"📥 Descarga:\n{zip_url}\n\n"
            f"¡Disfruta tu curso offline! 🎓"
        )
        
        # Update session state
        if session_id in active_sessions:
            active_sessions[session_id]['status'] = 'completed'
            active_sessions[session_id]['result'] = result
        
    except Exception as e:
        logger.error(f"❌ Error en generación: {e}", exc_info=True)
        
        socketio.emit('generation_error', {
            'session_id': session_id,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }, room=session_id)
        
        send_whatsapp(
            from_number,
            f"❌ Error generando curso:\n{str(e)}\n\nIntenta nuevamente."
        )


# =============================================================================
# HTTP Endpoints
# =============================================================================

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "service": "eduzip-websocket-server",
        "status": "healthy",
        "active_sessions": len(active_sessions),
        "version": "1.0.0"
    }), 200


@app.route('/webhook/whatsapp', methods=['POST'])
def whatsapp_webhook():
    """Webhook de Twilio para WhatsApp"""
    try:
        # Obtener datos del mensaje
        message = request.form.get("Body", "")
        from_number = request.form.get("From", "")
        
        logger.info(f"📱 WhatsApp recibido de {from_number}: {message}")
        
        if not message:
            return "No message body", 400
        
        # Extraer parámetros
        tema, edad = extract_params_from_message(message)
        session_id = from_number.replace("whatsapp:", "").replace("+", "").replace(" ", "")
        
        # Crear sesión
        active_sessions[session_id] = {
            'from_number': from_number,
            'tema': tema,
            'edad': edad,
            'status': 'processing',
            'created_at': datetime.now().isoformat()
        }
        
        # Procesar en background
        socketio.start_background_task(
            target=lambda: asyncio.run(process_course_generation(session_id, tema, edad, from_number))
        )
        
        # Respuesta TwiML (opcional, ya enviamos por separado)
        response = MessagingResponse()
        return str(response), 200
        
    except Exception as e:
        logger.error(f"Error en webhook: {e}", exc_info=True)
        response = MessagingResponse()
        response.message(f"❌ Error: {str(e)}")
        return str(response), 500


@app.route('/sessions', methods=['GET'])
def list_sessions():
    """Lista sesiones activas"""
    return jsonify({
        "active_sessions": len(active_sessions),
        "sessions": list(active_sessions.keys())
    }), 200


@app.route('/sessions/<session_id>', methods=['GET'])
def get_session(session_id):
    """Obtiene información de una sesión"""
    if session_id in active_sessions:
        return jsonify(active_sessions[session_id]), 200
    else:
        return jsonify({"error": "Session not found"}), 404


# =============================================================================
# WebSocket Events
# =============================================================================

@socketio.on('connect')
def handle_connect():
    """Cliente conectado"""
    logger.info(f"🔌 Cliente conectado: {request.sid}")
    emit('connected', {'message': 'Conectado a EduZIP WebSocket'})


@socketio.on('disconnect')
def handle_disconnect():
    """Cliente desconectado"""
    logger.info(f"🔌 Cliente desconectado: {request.sid}")


@socketio.on('join')
def handle_join(data):
    """Cliente se une a una sala (sesión)"""
    session_id = data.get('session_id')
    if session_id:
        join_room(session_id)
        logger.info(f"👤 Cliente {request.sid} se unió a sesión {session_id}")
        emit('joined', {'session_id': session_id}, room=request.sid)


@socketio.on('leave')
def handle_leave(data):
    """Cliente sale de una sala"""
    session_id = data.get('session_id')
    if session_id:
        leave_room(session_id)
        logger.info(f"👤 Cliente {request.sid} salió de sesión {session_id}")
        emit('left', {'session_id': session_id}, room=request.sid)


@socketio.on('request_status')
def handle_status_request(data):
    """Cliente solicita estado de una sesión"""
    session_id = data.get('session_id')
    if session_id in active_sessions:
        emit('status_update', active_sessions[session_id], room=request.sid)
    else:
        emit('error', {'message': 'Session not found'}, room=request.sid)


# =============================================================================
# Main
# =============================================================================

if __name__ == '__main__':
    logger.info("🚀 Starting EduZIP WebSocket Server")
    logger.info(f"  Port: {PORT}")
    logger.info(f"  Project: {PROJECT_ID}")
    logger.info(f"  Bucket: {BUCKET_NAME}")
    
    socketio.run(app, host='0.0.0.0', port=PORT, debug=False)

