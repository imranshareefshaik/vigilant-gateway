import pytest
from httpx import ASGITransport, AsyncClient

from app import app


@pytest.fixture
async def async_client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest.mark.asyncio
async def test_submit_transaction_valid(async_client):
    payload = {
        "target_url": "https://example.com/charge",
        "payload": {"amount": 100, "currency": "usd"},
    }
    response = await async_client.post("/submit-transaction", json=payload)

    assert response.status_code == 202
    data = response.json()
    assert "transaction_id" in data
    assert data.get("status") == "QUEUED"


@pytest.mark.asyncio
async def test_submit_transaction_missing_target_url(async_client):
    payload = {"payload": {"amount": 100, "currency": "usd"}}
    response = await async_client.post("/submit-transaction", json=payload)

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_mock_stripe_endpoint(async_client):
    # Changed to .post() and matched our exact return dictionary
    response = await async_client.post("/mock-stripe", json={})

    assert response.status_code == 200
    assert response.json() == {"status": "paid", "vendor_tracking": "ch_mock_123"}