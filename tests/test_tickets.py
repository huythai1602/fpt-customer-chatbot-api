import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_ticket_lifecycle(client: AsyncClient):
    # Setup user and get token
    await client.post("/api/v1/auth/register", json={"email": "ticket@test.com", "password": "pass", "full_name": "Ticket User"})
    login_resp = await client.post("/api/v1/auth/login", data={"username": "ticket@test.com", "password": "pass"})
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Create a support ticket
    create_resp = await client.post("/api/v1/tickets", json={"content": "My laptop is broken", "description": "Need fix fast"}, headers=headers)
    assert create_resp.status_code == 201
    ticket_id = create_resp.json()["ticket_id"]

    # 2. List all user's tickets
    list_resp = await client.get("/api/v1/tickets", headers=headers)
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 1

    # 3. Update ticket status to InProgress
    update_resp = await client.put(f"/api/v1/tickets/{ticket_id}", json={"status": "InProgress"}, headers=headers)
    assert update_resp.status_code == 200
    assert update_resp.json()["status"] == "InProgress"

    # 4. Cancel (Soft Delete)
    del_resp = await client.delete(f"/api/v1/tickets/{ticket_id}", headers=headers)
    assert del_resp.status_code == 204

    # 5. Verify status transition
    get_resp = await client.get(f"/api/v1/tickets/{ticket_id}", headers=headers)
    assert get_resp.json()["status"] == "Canceled"
