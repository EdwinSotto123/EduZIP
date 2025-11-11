"""
Servidor A2A base para agentes remotos en Cloud Run
"""
from flask import Flask, request, jsonify
import logging
from typing import Callable, Dict, Any
from .types import AgentCard, TaskRequest, TaskResponse, TaskState

logger = logging.getLogger(__name__)


class A2AServer:
    """Servidor base para agentes que implementan protocolo A2A simplificado"""
    
    def __init__(
        self,
        agent_card: AgentCard,
        task_handler: Callable[[TaskRequest], Dict[str, Any]],
        port: int = 8080
    ):
        self.agent_card = agent_card
        self.task_handler = task_handler
        self.port = port
        self.app = Flask(__name__)
        
        # Configurar rutas
        self._setup_routes()
    
    def _setup_routes(self):
        """Configura las rutas del servidor"""
        
        @self.app.route('/health', methods=['GET'])
        def health():
            """Health check endpoint"""
            return jsonify({
                "status": "healthy",
                "agent": self.agent_card.name,
                "version": self.agent_card.version
            }), 200
        
        @self.app.route('/card', methods=['GET'])
        def card():
            """Retorna la AgentCard"""
            return jsonify(self.agent_card.to_dict()), 200
        
        @self.app.route('/task', methods=['POST'])
        def task():
            """Endpoint principal para recibir tareas"""
            try:
                data = request.get_json()
                
                # Crear TaskRequest
                task_request = TaskRequest(
                    task_id=data["task_id"],
                    session_id=data["session_id"],
                    message=data["message"],
                    metadata=data.get("metadata")
                )
                
                logger.info(f"📥 Received task {task_request.task_id}")
                
                # Ejecutar el handler del agente
                result = self.task_handler(task_request)
                
                # Crear respuesta
                response = TaskResponse(
                    task_id=task_request.task_id,
                    session_id=task_request.session_id,
                    state=TaskState.COMPLETED,
                    result=result
                )
                
                return jsonify(response.to_dict()), 200
                
            except Exception as e:
                logger.error(f"Error processing task: {e}", exc_info=True)
                
                task_id = data.get("task_id", "unknown")
                session_id = data.get("session_id", "unknown")
                
                error_response = TaskResponse(
                    task_id=task_id,
                    session_id=session_id,
                    state=TaskState.FAILED,
                    error=str(e)
                )
                
                return jsonify(error_response.to_dict()), 500
    
    def run(self):
        """Inicia el servidor"""
        logger.info(f"🚀 Starting A2A server for agent '{self.agent_card.name}' on port {self.port}")
        self.app.run(host='0.0.0.0', port=self.port)

