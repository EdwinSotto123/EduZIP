"""
Tipos comunes para comunicación A2A simplificada entre agentes EduZIP
"""
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from enum import Enum


class TaskState(Enum):
    """Estados de una tarea"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class AgentCard:
    """Metadatos de un agente"""
    name: str
    description: str
    url: str
    capabilities: List[str]
    version: str = "1.0.0"
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "url": self.url,
            "capabilities": self.capabilities,
            "version": self.version
        }


@dataclass
class Message:
    """Mensaje entre agentes"""
    role: str  # "user" | "assistant" | "system"
    content: str
    metadata: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "role": self.role,
            "content": self.content,
            "metadata": self.metadata or {}
        }


@dataclass
class Task:
    """Tarea enviada a un agente"""
    id: str
    session_id: str
    agent_name: str
    message: Message
    state: TaskState = TaskState.PENDING
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "session_id": self.session_id,
            "agent_name": self.agent_name,
            "message": self.message.to_dict(),
            "state": self.state.value,
            "result": self.result,
            "error": self.error
        }


@dataclass
class TaskRequest:
    """Request para enviar una tarea a un agente"""
    task_id: str
    session_id: str
    message: str
    metadata: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task_id,
            "session_id": self.session_id,
            "message": self.message,
            "metadata": self.metadata or {}
        }


@dataclass
class TaskResponse:
    """Respuesta de un agente"""
    task_id: str
    session_id: str
    state: TaskState
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task_id,
            "session_id": self.session_id,
            "state": self.state.value,
            "result": self.result,
            "error": self.error
        }

