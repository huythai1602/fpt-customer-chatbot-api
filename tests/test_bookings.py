import pytest
from httpx import AsyncClient
from datetime import datetime, timedelta, timezone

@pytest.mark.asyncio
async def test_booking_with_validation(client: AsyncClient):
    await client.post("/api/v1/auth/register", json={"email": "book@test.com", "password": "pass", "full_name": "Book User"})
    login_resp = await client.post("/api/v1/auth/login", data={"username": "book@test.com", "password": "pass"})
    headers = {"Authorization": f"Bearer {login_resp.json()['access_token']}"}

    # 1. Attempt to book with past time -> 400 error
    past_time = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
    resp = await client.post("/api/v1/bookings", json={"reason": "Meeting", "time": past_time}, headers=headers)
    assert resp.status_code == 400

    # 2. Create valid booking for future time
    future_time = (datetime.now(timezone.utc) + timedelta(days=2)).isoformat()
    create_resp = await client.post("/api/v1/bookings", json={"reason": "Meeting", "time": future_time}, headers=headers)
    assert create_resp.status_code == 201
    booking_id = create_resp.json()["booking_id"]

    # 3. Update booking time
    new_time = (datetime.now(timezone.utc) + timedelta(days=3)).isoformat()
    update_resp = await client.put(f"/api/v1/bookings/{booking_id}", json={"time": new_time}, headers=headers)
    assert update_resp.status_code == 200

    # 4. Cancel the booking
    del_resp = await client.delete(f"/api/v1/bookings/{booking_id}", headers=headers)
    assert del_resp.status_code == 204

    # 5. Verify cannot update canceled booking
    update_again_resp = await client.put(f"/api/v1/bookings/{booking_id}", json={"time": new_time}, headers=headers)
    assert update_again_resp.status_code == 400
    assert "Scheduled" in update_again_resp.json()["detail"]
