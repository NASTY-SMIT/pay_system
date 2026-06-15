import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_get_me(client: AsyncClient, user_token, test_user):
    resp = await client.get(
        "/users/me",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == test_user.id
    assert data["email"] == test_user.email
    assert data["full_name"] == test_user.full_name
    assert "password_hash" not in data


@pytest.mark.asyncio
async def test_get_me_no_token(client: AsyncClient):
    resp = await client.get("/users/me")
    # HTTPBearer returns 403 in older FastAPI, 401 in newer versions
    assert resp.status_code in (401, 403)


@pytest.mark.asyncio
async def test_get_my_accounts(client: AsyncClient, user_token, test_user):
    resp = await client.get(
        "/users/me/accounts",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert "balance" in data[0]


@pytest.mark.asyncio
async def test_get_my_payments_empty(client: AsyncClient, user_token):
    resp = await client.get(
        "/users/me/payments",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert resp.status_code == 200
    assert resp.json() == []
