import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_get_admin_me(client: AsyncClient, admin_token, test_admin):
    resp = await client.get(
        "/admins/me",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == test_admin.id
    assert data["email"] == test_admin.email
    assert data["full_name"] == test_admin.full_name


@pytest.mark.asyncio
async def test_create_user(client: AsyncClient, admin_token):
    resp = await client.post(
        "/users",
        json={
            "email": "newuser@example.com",
            "password": "newpassword123",
            "full_name": "New User",
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == "newuser@example.com"
    assert data["full_name"] == "New User"
    assert "id" in data


@pytest.mark.asyncio
async def test_create_user_duplicate_email(client: AsyncClient, admin_token, test_user):
    resp = await client.post(
        "/users",
        json={
            "email": test_user.email,
            "password": "somepassword",
            "full_name": "Duplicate",
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_list_users(client: AsyncClient, admin_token, test_user):
    resp = await client.get(
        "/users",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert "accounts" in data[0]


@pytest.mark.asyncio
async def test_update_user(client: AsyncClient, admin_token, test_user):
    resp = await client.patch(
        f"/users/{test_user.id}",
        json={"full_name": "Updated Name"},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert resp.status_code == 200
    assert resp.json()["full_name"] == "Updated Name"


@pytest.mark.asyncio
async def test_update_user_not_found(client: AsyncClient, admin_token):
    resp = await client.patch(
        "/users/99999",
        json={"full_name": "Nobody"},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_delete_user(client: AsyncClient, admin_token, test_user):
    resp = await client.delete(
        f"/users/{test_user.id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert resp.status_code == 204

    # Verify user is gone
    resp2 = await client.get(
        "/users",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert resp2.status_code == 200
    ids = [u["id"] for u in resp2.json()]
    assert test_user.id not in ids


@pytest.mark.asyncio
async def test_admin_routes_require_admin_token(client: AsyncClient, user_token):
    resp = await client.get(
        "/users",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert resp.status_code == 403
