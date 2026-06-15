from datetime import datetime, timedelta, timezone

import pytest
from httpx import AsyncClient
from jose import jwt

from app.config import settings


def _make_expired_token(user_id: int) -> str:
    expire = datetime.now(timezone.utc) - timedelta(minutes=10)
    payload = {"sub": str(user_id), "sub_type": "user", "exp": expire}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


@pytest.mark.asyncio
async def test_expired_token_returns_401(client: AsyncClient, test_user):
    expired = _make_expired_token(test_user.id)
    resp = await client.get(
        "/users/me",
        headers={"Authorization": f"Bearer {expired}"},
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_garbage_jwt_returns_401(client: AsyncClient):
    resp = await client.get(
        "/users/me",
        headers={"Authorization": "Bearer thisisnotavalidjwtatall"},
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_malformed_bearer_no_token_returns_403(client: AsyncClient):
    resp = await client.get("/users/me")
    assert resp.status_code in (401, 403)


@pytest.mark.asyncio
async def test_admin_expired_token_returns_401(client: AsyncClient, test_admin):
    expire = datetime.now(timezone.utc) - timedelta(minutes=5)
    payload = {"sub": str(test_admin.id), "sub_type": "admin", "exp": expire}
    expired = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)

    resp = await client.get(
        "/admins/me",
        headers={"Authorization": f"Bearer {expired}"},
    )
    assert resp.status_code == 401
