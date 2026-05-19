import pytest
from httpx import AsyncClient
from unittest.mock import AsyncMock, patch, MagicMock


@pytest.mark.asyncio
async def test_chat_ai_integration(client: AsyncClient):
    """Scenario 4: Chat with AI (mocked adapter for deterministic testing)."""
    # Setup user and get token
    await client.post("/api/v1/auth/register", json={"email": "chat@test.com", "password": "pass", "full_name": "Chat User"})
    login_resp = await client.post("/api/v1/auth/login", data={"username": "chat@test.com", "password": "pass"})
    headers = {"Authorization": f"Bearer {login_resp.json()['access_token']}"}

    # 1. Start new conversation (mock init so it doesn't call AI Core server)
    mock_init = AsyncMock(return_value={"status": "initialized"})
    with patch("services.chat_service.ai_adapter.init_conversation", mock_init):
        start_resp = await client.post("/api/v1/chat/conversations", headers=headers)
    assert start_resp.status_code == 201
    conv_id = start_resp.json()["conversation_id"]

    # 2. Send IT support query -> AI responds
    mock_send = AsyncMock(return_value={
        "role": "ai",
        "content": "Have you tried turning it off and on again? (IT Support)",
        "status": "completed",
    })
    with patch("services.chat_service.ai_adapter.send_message", mock_send):
        it_msg_resp = await client.post(
            f"/api/v1/chat/conversations/{conv_id}/messages",
            json={"content": "I have an IT problem with my laptop"},
            headers=headers,
        )
    assert it_msg_resp.status_code == 200
    assert "IT Support" in it_msg_resp.json()["content"]

    # 3. Request to create ticket -> HITL interrupt
    mock_hitl = AsyncMock(return_value={
        "role": "ai",
        "content": "Confirmation Required: Create a new support ticket",
        "status": "requires_confirmation",
    })
    with patch("services.chat_service.ai_adapter.send_message", mock_hitl):
        ticket_msg_resp = await client.post(
            f"/api/v1/chat/conversations/{conv_id}/messages",
            json={"content": "I want to create a ticket"},
            headers=headers,
        )
    assert ticket_msg_resp.status_code == 200
    assert ticket_msg_resp.json()["status"] == "requires_confirmation"

    # 4. Confirm action -> AI tool calls Backend API -> Ticket created in database
    async def mock_confirm_and_create(conv_id_arg, action, jwt_token=None):
        """Simulate what the real AI Core does: call the ticket API."""
        resp = await client.post(
            "/api/v1/tickets",
            json={"content": "Ticket generated via AI Chat", "description": "User requested IT support ticket via chatbot"},
            headers=headers,
        )
        return {
            "role": "ai",
            "content": f"Action confirmed. Ticket created successfully with ID: {resp.json()['ticket_id']}",
            "status": "completed",
            "action_type": "confirmed",
        }

    with patch("services.chat_service.ai_adapter.confirm_action", side_effect=mock_confirm_and_create):
        confirm_resp = await client.post(
            f"/api/v1/chat/conversations/{conv_id}/confirm",
            json={"action": "confirm"},
            headers=headers,
        )
    assert confirm_resp.status_code == 200
    assert "confirmed" in confirm_resp.json()["content"].lower() or "ticket" in confirm_resp.json()["content"].lower()

    # 5. Verify ticket exists via Ticket API
    tickets_resp = await client.get("/api/v1/tickets", headers=headers)
    assert tickets_resp.status_code == 200
    assert len(tickets_resp.json()) == 1
    assert tickets_resp.json()[0]["content"] == "Ticket generated via AI Chat"
