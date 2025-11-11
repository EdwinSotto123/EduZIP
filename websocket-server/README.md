# 🌐 WebSocket Server - EduZIP

Servidor WebSocket en Cloud Run para manejar conexiones en tiempo real y webhooks de WhatsApp.

## 🎯 Funcionalidades

### 1. Webhook de WhatsApp (Twilio)
- Recibe mensajes de WhatsApp
- Extrae tema y edad del mensaje
- Inicia generación de curso en background
- Envía notificaciones de progreso

### 2. WebSocket en Tiempo Real
- Conexiones WebSocket para clientes
- Salas por sesión (session_id)
- Eventos de progreso en tiempo real
- Actualizaciones de estado

### 3. Integración con Coordinator
- Llama al coordinator para generar cursos
- Gestiona múltiples sesiones simultáneas
- Envía actualizaciones vía WebSocket y WhatsApp

## 📡 Endpoints

### HTTP Endpoints

**GET /health**
```bash
curl https://websocket-server-xxx.run.app/health
```

**POST /webhook/whatsapp**
- Webhook para Twilio
- Recibe mensajes de WhatsApp
- Inicia generación de curso

**GET /sessions**
- Lista sesiones activas

**GET /sessions/<session_id>**
- Información de una sesión específica

### WebSocket Events

**Cliente → Servidor**
- `connect`: Conexión inicial
- `join`: Unirse a sala de sesión
- `leave`: Salir de sala
- `request_status`: Solicitar estado de sesión

**Servidor → Cliente**
- `connected`: Confirmación de conexión
- `generation_started`: Generación iniciada
- `generation_completed`: Curso generado
- `generation_error`: Error en generación
- `status_update`: Actualización de estado

## 🚀 Deploy

```bash
cd websocket-server
deploy-cloudrun.bat
```

## 🔧 Variables de Entorno

### Requeridas
```bash
PROJECT_ID=simplia-465814
REGION=us-central1
BUCKET_NAME=mi-bucket-eduzip
```

### Twilio (para WhatsApp)
```bash
TWILIO_ACCOUNT_SID=ACxxxx...
TWILIO_AUTH_TOKEN=xxxx...
TWILIO_WHATSAPP_FROM=whatsapp:+14155238886
```

### URLs de Agentes
```bash
AGENT_STRUCTURE_URL=https://agent-structure-xxx.run.app
AGENT_IMAGE_URL=https://agent-image-xxx.run.app
AGENT_CONTENT_URL=https://agent-content-xxx.run.app
AGENT_QUIZ_URL=https://agent-quiz-xxx.run.app
```

## 📱 Configuración de Twilio

1. Ve a Twilio Console
2. Configura el Webhook URL:
   ```
   https://websocket-server-xxx.run.app/webhook/whatsapp
   ```
3. Selecciona método: POST
4. Guarda la configuración

## 🧪 Testing

### Test webhook local
```bash
curl -X POST http://localhost:8080/webhook/whatsapp \
  -d "Body=Necesito un curso de matemáticas para edad 10" \
  -d "From=whatsapp:+51987654321"
```

### Test WebSocket (Python)
```python
import socketio

sio = socketio.Client()

@sio.on('generation_started')
def on_started(data):
    print('Generación iniciada:', data)

@sio.on('generation_completed')
def on_completed(data):
    print('Generación completada:', data)

sio.connect('http://localhost:8080')
sio.emit('join', {'session_id': 'test-session'})
sio.wait()
```

## 📊 Flujo de Trabajo

```
WhatsApp → Twilio → Webhook → WebSocket Server
                                    ↓
                            Coordinator Agent
                                    ↓
                      [Agentes en Cloud Run]
                                    ↓
                          Curso generado
                                    ↓
                    WhatsApp ← Usuario recibe link
```

## 🔐 Seguridad

- Validación de mensajes de Twilio (TwiML signatures)
- CORS configurado para WebSocket
- Variables de entorno para credenciales
- No expone credenciales en logs

## 🎓 Casos de Uso

1. **Maestro rural**: Envía mensaje por WhatsApp, recibe curso offline
2. **Monitoreo en tiempo real**: Admin conecta vía WebSocket para ver progreso
3. **Multi-tenant**: Múltiples sesiones simultáneas

---

**Integración completa WhatsApp + WebSocket + Coordinator** ✅

