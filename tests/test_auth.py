import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_register_user(client: AsyncClient):
    response = await client.post(
        "/api/v1/auth/register",
        json={"email": "test@example.com", "password": "password123", "full_name": "Test User"}
    )
    assert response.status_code == 201
    assert response.json()["email"] == "test@example.com"

@pytest.mark.asyncio
async def test_login_user(client: AsyncClient):
    await client.post(
        "/api/v1/auth/register",
        json={"email": "test2@example.com", "password": "password123", "full_name": "Test User"}
    )
    response = await client.post(
        "/api/v1/auth/login",
        data={"username": "test2@example.com", "password": "password123"}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()
