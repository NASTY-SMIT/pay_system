import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_patch_user_empty_body_no_change(
    client: AsyncClient, admin_token, test_user
):
    resp = await client.patch(
        f"/users/{test_user.id}",
        json={},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["email"] == test_user.email
    assert data["full_name"] == test_user.full_name


@pytest.mark.asyncio
async def test_delete_nonexistent_user_returns_404(client: AsyncClient, admin_token):
    resp = await client.delete(
        "/users/99999",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_created_user_can_login(client: AsyncClient, admin_token):
    create_resp = await client.post(
        "/users",
        json={
            "email": "brand_new@example.com",
            "password": "securepass99",
            "full_name": "Brand New",
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert create_resp.status_code == 201

    login_resp = await client.post(
        "/auth/login",
        json={"email": "brand_new@example.com", "password": "securepass99"},
    )
    assert login_resp.status_code == 200
    assert "access_token" in login_resp.json()


@pytest.mark.asyncio
async def test_update_user_email_to_duplicate_returns_400(
    client: AsyncClient, admin_token, test_user
):
    # создаём второго пользователя
    create_resp = await client.post(
        "/users",
        json={
            "email": "second@example.com",
            "password": "pass123",
            "full_name": "Second User",
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert create_resp.status_code == 201
    second_id = create_resp.json()["id"]

    # пытаемся переназначить email, который уже занят
    resp = await client.patch(
        f"/users/{second_id}",
        json={"email": test_user.email},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert resp.status_code == 400
