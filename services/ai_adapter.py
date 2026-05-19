"""
AI Core Adapter — Pure HTTP client.

Calls the AI Core Server (port 8001) via HTTP.
No LangGraph imports, no namespace collision, no sys.path manipulation.
Clean separation of concerns.
"""
import os
import httpx
import logging
from config import settings

logger = logging.getLogger(__name__)

AI_CORE_URL = settings.AI_CORE_URL or os.getenv("AI_CORE_URL", "http://localhost:8001")
_client = httpx.AsyncClient(base_url=AI_CORE_URL, timeout=120.0)


class AICoreAdapter:
    """Thin HTTP adapter to communicate with the AI Core Server."""

    async def init_conversation(self, conversation_id: str, user_context: dict):
        resp = await _client.post(
            f"/conversations/{conversation_id}/init",
            json={"user_id": str(user_context.get("user_id", "api_user"))},
        )
        resp.raise_for_status()
        return resp.json()

    async def send_message(self, conversation_id: str, message: str, jwt_token: str = None):
        resp = await _client.post(
            f"/conversations/{conversation_id}/messages",
            json={"content": message, "jwt_token": jwt_token},
        )
        if resp.status_code != 200:
            logger.error(f"AI Core error: {resp.status_code} {resp.text}")
            return {
                "role": "ai",
                "content": f"AI service error: {resp.text}",
                "status": "error",
            }
        return resp.json()

    async def confirm_action(self, conversation_id: str, action: str, jwt_token: str = None):
        resp = await _client.post(
            f"/conversations/{conversation_id}/confirm",
            json={"action": action, "jwt_token": jwt_token},
        )
        if resp.status_code != 200:
            logger.error(f"AI Core confirm error: {resp.status_code} {resp.text}")
            return {
                "role": "ai",
                "content": f"AI service error: {resp.text}",
                "status": "error",
            }
        return resp.json()

    async def get_history(self, conversation_id: str):
        resp = await _client.get(f"/conversations/{conversation_id}/history")
        if resp.status_code != 200:
            return []
        return resp.json()


ai_adapter = AICoreAdapter()
