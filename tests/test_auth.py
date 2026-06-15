import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_user_login_success(client: AsyncClient, test_user):
    resp = await client.post(
        "/auth/login",
        json={"email": test_user.email, "password": "testpassword"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_user_login_wrong_password(client: AsyncClient, test_user):
    resp = await client.post(
        "/auth/login",
        json={"email": test_user.email, "password": "wrongpassword"},
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_user_login_nonexistent(client: AsyncClient):
    resp = await client.post(
        "/auth/login",
        json={"email": "nobody@example.com", "password": "password"},
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_admin_login_success(client: AsyncClient, test_admin):
    resp = await client.post(
        "/auth/admin/login",
        json={"email": test_admin.email, "password": "adminpassword"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_admin_login_wrong_password(client: AsyncClient, test_admin):
    resp = await client.post(
        "/auth/admin/login",
        json={"email": test_admin.email, "password": "wrongpassword"},
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_user_token_cannot_access_admin_endpoint(client: AsyncClient, user_token):
    resp = await client.get(
        "/admins/me",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_admin_token_cannot_access_user_endpoint(client: AsyncClient, admin_token):
    resp = await client.get(
        "/users/me",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert resp.status_code == 403
