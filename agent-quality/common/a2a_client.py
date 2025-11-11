"""
Cliente A2A simplificado para comunicación entre agentes
"""
import aiohttp
import logging
from typing import Dict, Any, Optional
from .types import AgentCard, TaskRequest, TaskResponse, TaskState

logger = logging.getLogger(__name__)


class A2AClient:
    """Cliente para comunicarse con agentes remotos usando protocolo A2A simplificado"""
    
    def __init__(self, agent_url: str, timeout: int = 300):
        self.agent_url = agent_url.rstrip('/')
        self.timeout = timeout
        self._card: Optional[AgentCard] = None
    
    async def get_agent_card(self) -> AgentCard:
        """Obtiene la AgentCard del agente remoto"""
        if self._card:
            return self._card
        
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{self.agent_url}/card",
                timeout=aiohttp.ClientTimeout(total=10)
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    self._card = AgentCard(**data)
                    return self._card
                else:
                    raise Exception(f"Failed to get agent card: {response.status}")
    
    async def send_task(self, task_request: TaskRequest) -> TaskResponse:
        """Envía una tarea al agente remoto"""
        logger.info(f"📤 Sending task {task_request.task_id} to {self.agent_url}")
        
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.agent_url}/task",
                json=task_request.to_dict(),
                headers={"Content-Type": "application/json"},
                timeout=aiohttp.ClientTimeout(total=self.timeout)
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    logger.info(f"✓ Task {task_request.task_id} completed")
                    return TaskResponse(
                        task_id=data["task_id"],
                        session_id=data["session_id"],
                        state=TaskState(data["state"]),
                        result=data.get("result"),
                        error=data.get("error")
                    )
                else:
                    error_text = await response.text()
                    logger.error(f"✗ Task {task_request.task_id} failed: {error_text}")
                    return TaskResponse(
                        task_id=task_request.task_id,
                        session_id=task_request.session_id,
                        state=TaskState.FAILED,
                        error=f"HTTP {response.status}: {error_text}"
                    )
    
    async def health_check(self) -> bool:
        """Verifica si el agente está disponible"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.agent_url}/health",
                    timeout=aiohttp.ClientTimeout(total=5)
                ) as response:
                    return response.status == 200
        except Exception as e:
            logger.error(f"Health check failed for {self.agent_url}: {e}")
            return False

