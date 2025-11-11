# 🎓 EduZIP - Arquitectura Multi-Agente

**Sistema inteligente de generación de cursos educativos offline para zonas rurales usando agentes especializados**

---

## 🌍 El Problema

En **zonas rurales de Latinoamérica**, millones de estudiantes enfrentan una barrera crítica:

❌ **Conectividad limitada o inexistente**: No hay internet estable ni asequible  
❌ **Costos prohibitivos**: Los datos móviles son caros y limitados  
❌ **Falta de contenido offline**: Las plataformas educativas requieren conexión constante  
❌ **Docentes con recursos limitados**: No pueden crear material educativo de calidad rápidamente  

### 📊 Datos del Problema

- **70% de escuelas rurales** en Perú no tienen acceso a internet estable
- **Costo de datos móviles**: 3-5 veces más caro que en zonas urbanas
- **Maestros rurales**: Ganan ~40% menos y tienen menos tiempo para preparar clases
- **Resultado**: Brecha educativa digital que afecta a millones de estudiantes

---

## 💡 La Solución: EduZIP

**EduZIP** es un sistema de **2 capas** que genera cursos educativos completos y los entrega como archivos ZIP offline:

### **Capa 1: Generación en la Nube** ☁️
Sistema multi-agente que genera cursos completos con IA en segundos

### **Capa 2: App Android Offline** 📱
App que descomprime y muestra el curso sin necesidad de internet

### 🎯 Flujo Completo

```
📱 Profesor envía mensaje WhatsApp:
   "Necesito un curso de matemáticas sobre fracciones para niños de 10 años"
        ↓
☁️  Sistema multi-agente genera en 3-5 minutos:
   • Estructura del curso (3-5 subtemas)
   • Imágenes educativas generadas con IA
   • Contenido HTML interactivo
   • Quizzes de 10 preguntas
        ↓
📦 Empaqueta todo en un ZIP (~2-5 MB)
        ↓
📲 Envía enlace de descarga por WhatsApp
        ↓
📱 Profesor descarga el ZIP (con datos móviles baratos)
        ↓
🎓 App EduZIP descomprime y muestra el curso OFFLINE
        ↓
👨‍🎓 Estudiantes aprenden sin internet
        ↓
📊 App genera archivo de notas (JSON)
        ↓
👩‍🏫 Profesor recopila notas vía Bluetooth o datos móviles
```

### 💰 Costo por Curso

- **Generación con IA**: ~$0.025 USD
- **Descarga del ZIP**: ~$0.01 USD (2-5 MB de datos)
- **Total**: **~$0.035 USD** por curso completo

Compare con:
- ❌ Plataforma educativa online: $10-50 USD/mes + internet constante
- ❌ Material impreso: $5-15 USD por curso

---

## 🤖 Arquitectura Multi-Agente

EduZIP usa **4 agentes especializados** que trabajan en conjunto para generar cursos completos:

```
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│  📱 WhatsApp (Twilio Webhook)                               │
│       ↓                                                     │
│  ☁️  Cloud Function (eduzip-whatsapp)                      │
│       ↓                                                     │
│  🎯 Coordinator Agent (Orquestador)                         │
│       │                                                     │
│       ├─→ 📋 agent-structure (Cloud Run)                   │
│       │     └─→ Genera estructura con 3-5 subtemas         │
│       │         Modelo: Gemini 2.5 Flash                   │
│       │                                                     │
│       └─→ Para cada subtema (en secuencia):                │
│            │                                                │
│            ├─→ 🎨 agent-image (Cloud Run)                  │
│            │     └─→ Genera 2-3 imágenes educativas        │
│            │         Modelo: Gemini 2.5 Flash Image        │
│            │                                                │
│            ├─→ 📝 agent-content (Cloud Run)                │
│            │     └─→ Genera contenido HTML interactivo     │
│            │         Modelo: Gemini 2.5 Pro               │
│            │                                                │
│            └─→ 📝 agent-quiz (Cloud Run)                   │
│                  └─→ Genera quiz de 10 preguntas           │
│                      Modelo: Gemini 2.5 Flash             │
│                                                             │
│  📦 Empaqueta en ZIP y sube a GCS                           │
│  🔗 Genera URL pública de descarga                          │
│  📲 Envía enlace por WhatsApp                               │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 📋 Resumen de Agentes

### 1. 🎯 **Coordinator Agent** (Orquestador)

**Responsabilidad**: Coordina todos los agentes para generar el curso completo

**Funciones**:
- Recibe solicitud de curso (tema + edad)
- Orquesta llamadas secuenciales a todos los agentes
- Gestiona el estado de la generación
- Ensambla el resultado final

**Tecnología**: Python + `A2AClient` (comunicación entre agentes)

**Deploy**: Se usa como módulo dentro del Cloud Function

---

### 2. 📋 **agent-structure** (Generador de Estructura)

**Responsabilidad**: Analiza el tema y genera la estructura del curso

**Funciones**:
- Divide el tema en 3-5 subtemas progresivos
- Define conceptos clave por subtema
- Especifica qué imágenes se necesitan
- Genera prompts detallados para generación de imágenes

**Input**:
```json
{
  "tema": "El Sistema Solar",
  "edad": 10
}
```

**Output**:
```json
{
  "tema_principal": "El Sistema Solar",
  "descripcion_general": "...",
  "subtemas": [
    {
      "id": 1,
      "titulo": "Introducción al Sistema Solar",
      "conceptos_clave": ["planetas", "órbitas", "sol"],
      "imagenes_necesarias": [
        {
          "id": "img_1_1",
          "prompt_generacion": "Ilustración del Sistema Solar para niños de 10 años..."
        }
      ]
    }
  ]
}
```

**Modelo IA**: Gemini 2.5 Flash  
**Deploy**: Cloud Run  
**Tiempo**: 30-60 segundos  
**Costo**: ~$0.002 por curso

---

### 3. 🎨 **agent-image** (Generador de Imágenes)

**Responsabilidad**: Genera imágenes educativas personalizadas usando IA

**Funciones**:
- Genera 2-3 imágenes por subtema
- Sube imágenes a Google Cloud Storage (GCS)
- Hace las imágenes públicamente accesibles
- Retorna URLs de las imágenes

**Input**:
```json
{
  "session_id": "session123",
  "subtema_id": 1,
  "imagenes_spec": [
    {
      "id": "img_1_1",
      "prompt_generacion": "Ilustración del Sistema Solar..."
    }
  ]
}
```

**Output**:
```json
{
  "imagenes": [
    {
      "id": "img_1_1",
      "filename": "img_1_1.png",
      "url": "https://storage.googleapis.com/.../img_1_1.png",
      "descripcion": "Ilustración del Sistema Solar"
    }
  ]
}
```

**Modelo IA**: Gemini 2.5 Flash Image  
**Deploy**: Cloud Run  
**Tiempo**: 10-15 segundos por imagen  
**Costo**: ~$0.015 por curso (9 imágenes)

---

### 4. 📝 **agent-content** (Generador de Contenido)

**Responsabilidad**: Genera contenido HTML educativo interactivo

**Funciones**:
- Crea contenido HTML completo por subtema
- Integra las imágenes generadas
- Diseño responsive y atractivo
- Mínimo 5 secciones educativas por subtema

**Input**:
```json
{
  "tema": "El Sistema Solar",
  "subtema": {"titulo": "Introducción...", "conceptos_clave": [...]},
  "imagenes": [...],
  "edad": 10
}
```

**Output**:
```json
{
  "contenido_html": "<!DOCTYPE html>...</html>"
}
```

**Características del HTML**:
- ✅ Header con gradiente morado-azul
- ✅ Secciones educativas claras
- ✅ Imágenes integradas
- ✅ Diseño responsive (móvil/tablet)
- ✅ Botón "Ir al Quiz"

**Modelo IA**: Gemini 2.5 Pro  
**Deploy**: Cloud Run  
**Tiempo**: 20-30 segundos por subtema  
**Costo**: ~$0.005 por curso

---

### 5. 📝 **agent-quiz** (Generador de Quizzes)

**Responsabilidad**: Genera quizzes interactivos para evaluar el aprendizaje

**Funciones**:
- Crea 10 preguntas por subtema
- 4 opciones de respuesta por pregunta
- Feedback educativo detallado
- Sistema de tracking de respuestas

**Input**:
```json
{
  "tema": "El Sistema Solar",
  "subtema": {"titulo": "Introducción...", "conceptos_clave": [...]},
  "edad": 10
}
```

**Output**:
```json
{
  "quiz_html": "<!DOCTYPE html>...</html>"
}
```

**Características del Quiz**:
- ✅ 10 preguntas con emoji
- ✅ Feedback inmediato (correcto/incorrecto)
- ✅ Explicación educativa de cada respuesta
- ✅ Sistema de puntuación
- ✅ JSON de resultados exportable

**Modelo IA**: Gemini 2.5 Flash  
**Deploy**: Cloud Run  
**Tiempo**: 15-20 segundos por subtema  
**Costo**: ~$0.003 por curso

---

## 🔌 Comunicación A2A (Agent-to-Agent)

Los agentes se comunican usando un **protocolo A2A simplificado**:

### Endpoints estándar de cada agente:

- `GET /health` → Health check
- `GET /card` → Metadatos del agente (AgentCard)
- `POST /task` → Recibe y procesa tareas

### Ejemplo de comunicación:

**Coordinator → agent-structure**

```python
# Coordinator envía tarea
client = A2AClient("https://agent-structure-xxx.run.app")

response = await client.send_task(
    TaskRequest(
        task_id="uuid-1234",
        session_id="session-abc",
        message="Genera estructura para: El Sistema Solar",
        metadata={"tema": "El Sistema Solar", "edad": 10}
    )
)

# agent-structure procesa y responde
TaskResponse(
    task_id="uuid-1234",
    state="completed",
    result={
        "estructura": {...},
        "subtemas_count": 4
    }
)
```

---

## 🚀 Quick Start

### 1. Deploy cada agente a Cloud Run

Cada agente tiene su propio Dockerfile y debe deployarse individualmente:

```bash
# Ejemplo para agent-structure
cd agent-structure-course
gcloud builds submit --tag gcr.io/simplia-465814/agent-structure
gcloud run deploy agent-structure \
  --image gcr.io/simplia-465814/agent-structure \
  --region us-central1 \
  --platform managed \
  --allow-unauthenticated \
  --memory 2Gi

# Repetir para: agent-image, agent-content, agent-quiz
```

### 2. Obtener URLs de los servicios

```bash
gcloud run services list --region=us-central1
```

### 3. Configurar coordinator

Agrega las URLs como variables de entorno:

```bash
export AGENT_STRUCTURE_URL=https://agent-structure-xxx.run.app
export AGENT_IMAGE_URL=https://agent-image-xxx.run.app
export AGENT_CONTENT_URL=https://agent-content-xxx.run.app
export AGENT_QUIZ_URL=https://agent-quiz-xxx.run.app
```

### 4. Usar el coordinator

```python
from coordinator.coordinator_agent import generate_course

# Genera un curso completo
result = await generate_course(
    tema="El Sistema Solar",
    edad=10,
    session_id="session123"
)

# Resultado incluye:
# - estructura: Estructura completa del curso
# - subtemas_procesados: Contenido, imágenes y quizzes
# - total_imagenes: Cantidad de imágenes generadas
# - status: Estado de la generación
```

---

## 📁 Estructura del Proyecto

```
eduzip-agents/
├── common/                         # 📦 Sistema A2A simplificado
│   ├── __init__.py
│   ├── types.py                    # AgentCard, Task, Message, etc.
│   ├── a2a_client.py               # Cliente para comunicación entre agentes
│   └── a2a_server.py               # Servidor base para agentes Cloud Run
│
├── coordinator/                    # 🎯 Orquestador principal
│   ├── __init__.py
│   ├── coordinator_agent.py        # Lógica de orquestación
│   ├── requirements.txt
│   └── README.md
│
├── agent-structure-course/         # 📋 Agente Cloud Run
│   ├── structure_server.py         # Servidor A2A
│   ├── Dockerfile
│   ├── cloudbuild.yaml
│   ├── requirements.txt
│   └── deploy-cloudrun.bat
│
├── agent-image-generator/          # 🎨 Agente Cloud Run
│   ├── image_server.py
│   ├── Dockerfile
│   ├── cloudbuild.yaml
│   └── requirements.txt
│
├── agent-content-generator/        # 📝 Agente Cloud Run (contenido)
│   ├── content_server.py
│   ├── Dockerfile
│   ├── cloudbuild.yaml
│   └── requirements.txt
│
├── agent-quiz-generator/           # 📝 Agente Cloud Run (quizzes)
│   ├── quiz_server.py
│   ├── Dockerfile
│   ├── cloudbuild.yaml
│   └── requirements.txt
│
├── cloud-function/                 # ☁️ Cloud Function WhatsApp
│   ├── main.py                     # Webhook de Twilio
│   ├── generador_curso_con_imagenes.py
│   └── requirements.txt
│
└── README.md                       # 📖 Este archivo
```

---

## 📊 Tabla Resumen de Agentes

| # | Agente | Responsabilidad | Input | Output | Modelo IA | Tiempo | Costo |
|---|--------|-----------------|-------|--------|-----------|--------|-------|
| 1 | **coordinator** | Orquesta todos los agentes | tema, edad | curso completo | - | - | - |
| 2 | **agent-structure** | Genera estructura con subtemas | tema, edad | estructura JSON | Gemini 2.5 Flash | 30-60s | $0.002 |
| 3 | **agent-image** | Genera imágenes educativas | subtema, prompts | URLs de imágenes | Gemini 2.5 Flash Image | 10-15s/img | $0.015 |
| 4 | **agent-content** | Genera contenido HTML | subtema, imágenes | HTML completo | Gemini 2.5 Pro | 20-30s | $0.005 |
| 5 | **agent-quiz** | Genera quizzes de 10 preguntas | subtema, conceptos | HTML quiz | Gemini 2.5 Flash | 15-20s | $0.003 |

**Total por curso**: ~3-5 minutos | **$0.025 USD**

---

## 🎯 Ventajas de la Arquitectura

| Ventaja | Descripción | Beneficio |
|---------|-------------|-----------|
| ✅ **Escalabilidad** | Cada agente escala independientemente en Cloud Run | Maneja picos de demanda sin afectar otros agentes |
| ✅ **Modularidad** | Cada agente tiene una responsabilidad única | Fácil mantenimiento y actualización |
| ✅ **Resiliencia** | Si un agente falla, no afecta a los demás | Sistema robusto y confiable |
| ✅ **Económico** | Solo pagas por uso real (Cloud Run) | ~$0.025 por curso vs $10-50/mes online |
| ✅ **Offline-first** | Cursos descargables que funcionan sin internet | Ideal para zonas rurales sin conectividad |
| ✅ **Comunicación A2A** | Protocolo estandarizado entre agentes | Interoperabilidad y extensibilidad |

---

## 📚 Documentación Adicional

- **[coordinator/README.md](./coordinator/README.md)**: Documentación del orquestador
- **[common/](./common/)**: Sistema A2A simplificado (types, client, server)
- **Cada agente**: Tiene su propio `*_server.py` con documentación inline

---

## 🔧 Configuración

### Variables de Entorno Requeridas

**Para cada agente (Cloud Run)**:
```bash
PROJECT_ID=simplia-465814
REGION=us-central1
BUCKET_NAME=mi-bucket-eduzip  # Solo para agent-image
```

**Para el coordinator**:
```bash
PROJECT_ID=simplia-465814
REGION=us-central1
BUCKET_NAME=mi-bucket-eduzip

# URLs de agentes (obtenidas después del deploy)
AGENT_STRUCTURE_URL=https://agent-structure-xxx-uc.a.run.app
AGENT_IMAGE_URL=https://agent-image-xxx-uc.a.run.app
AGENT_CONTENT_URL=https://agent-content-xxx-uc.a.run.app
AGENT_QUIZ_URL=https://agent-quiz-xxx-uc.a.run.app
```

---

## 🧪 Testing

### Test de un agente individual

```bash
# Health check
curl https://agent-structure-xxx.run.app/health

# Agent card (metadatos)
curl https://agent-structure-xxx.run.app/card

# Enviar tarea de prueba
curl -X POST https://agent-structure-xxx.run.app/task \
  -H "Content-Type: application/json" \
  -d '{
    "task_id": "test-123",
    "session_id": "session-abc",
    "message": "Genera estructura",
    "metadata": {"tema": "El Sistema Solar", "edad": 10}
  }'
```

### Test del coordinator

```python
import asyncio
from coordinator.coordinator_agent import generate_course

async def test():
    print("🚀 Iniciando generación de curso...")
    
    result = await generate_course(
        tema="El Sistema Solar",
        edad=10,
        session_id="test-123"
    )
    
    print(f"✅ Status: {result['status']}")
    print(f"📚 Subtemas: {result['total_subtemas']}")
    print(f"🎨 Imágenes: {result['total_imagenes']}")
    print(f"📋 Estructura: {result['estructura']['tema_principal']}")

asyncio.run(test())
```

---

## 💰 Desglose de Costos

### Por Curso (3 subtemas, 9 imágenes)

| Componente | Cantidad | Costo Unitario | Total |
|------------|----------|----------------|-------|
| agent-structure | 1 llamada | $0.002 | $0.002 |
| agent-image | 9 imágenes | $0.0015/img | $0.015 |
| agent-content | 3 subtemas | $0.0015/subtema | $0.005 |
| agent-quiz | 3 subtemas | $0.001/subtema | $0.003 |
| **TOTAL** | - | - | **$0.025** |

### Comparación con Alternativas

| Solución | Costo | Conectividad | Escalabilidad |
|----------|-------|--------------|---------------|
| **EduZIP** | **$0.025/curso** | ✅ Offline | ✅ Ilimitada |
| Plataforma online | $10-50/mes | ❌ Internet constante | ⚠️ Limitada por ancho de banda |
| Material impreso | $5-15/curso | ✅ Offline | ❌ Producción física |
| Tutorías privadas | $15-50/hora | N/A | ❌ No escalable |

---

## ✅ Checklist de Implementación

### Fase 1: Setup Inicial
- [ ] Crear bucket GCS: `gs://mi-bucket-eduzip`
- [ ] Configurar permisos públicos en el bucket
- [ ] Habilitar APIs: Cloud Run, Cloud Build, Vertex AI

### Fase 2: Deploy Agentes
- [ ] Deploy `agent-structure` a Cloud Run
- [ ] Deploy `agent-image` a Cloud Run
- [ ] Deploy `agent-content` a Cloud Run
- [ ] Deploy `agent-quiz` a Cloud Run
- [ ] Obtener y guardar URLs de todos los servicios

### Fase 3: Configuración
- [ ] Configurar URLs en coordinator
- [ ] Test health checks de todos los agentes
- [ ] Test end-to-end del coordinator

### Fase 4: Integración WhatsApp
- [ ] Configurar Cloud Function con Twilio
- [ ] Integrar coordinator en Cloud Function
- [ ] Test flujo completo WhatsApp → Curso → WhatsApp

---

## 📈 Impacto Esperado

### Alcance

- **1 maestro** puede generar **10-20 cursos/mes**
- **1 curso** puede servir a **30-50 estudiantes**
- **Costo total**: **$0.50-1.00 USD/mes por maestro**

### Ejemplo de Escuela Rural

- **5 maestros** × 15 cursos/mes = **75 cursos generados**
- **75 cursos** × 40 estudiantes = **3,000 estudiantes impactados**
- **Costo total**: **$1.88 USD/mes** (~$0.025 × 75)

Compare con:
- ❌ Internet para 3,000 estudiantes: **$3,000-15,000 USD/mes**
- ❌ Material impreso: **$375-1,125 USD/mes**

### ROI (Return on Investment)

**EduZIP reduce costos en 99.8%** mientras permite educación offline de calidad.

---

## 🎓 Casos de Uso

1. **Escuelas Rurales**: Maestros generan cursos offline para estudiantes sin internet
2. **ONGs Educativas**: Distribución masiva de contenido educativo en zonas remotas
3. **Emergencias**: Educación continuada durante desastres naturales o pandemias
4. **Homeschooling**: Padres generan cursos personalizados para sus hijos
5. **Capacitación Laboral**: Empresas rurales entrenan empleados sin conectividad

---
