import hashlib
import uuid
from decimal import Decimal

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings


def make_signature(account_id: int, amount, transaction_id: str, user_id: int) -> str:
    data = f"{account_id}{amount}{transaction_id}{user_id}"
    return hashlib.sha256(f"{data}{settings.WEBHOOK_SECRET}".encode()).hexdigest()


@pytest.mark.asyncio
async def test_get_my_accounts_empty(client: AsyncClient, admin_token):
    # UserService.create_user всегда создаёт счёт, поэтому создаём пользователя напрямую
    from app.repositories.user import UserRepository
    from app.repositories.account import AccountRepository
    from app.services.auth import hash_password
    from tests.conftest import TestingSessionLocal

    async with TestingSessionLocal() as raw_session:
        repo = UserRepository(raw_session)
        bare_user = await repo.create(
            email="bare@example.com",
            password_hash=hash_password("barepass"),
            full_name="Bare User",
        )
        await raw_session.commit()

        accounts = await AccountRepository(raw_session).get_by_user_id(bare_user.id)
        assert accounts == []

    login_resp = await client.post(
        "/auth/login",
        json={"email": "bare@example.com", "password": "barepass"},
    )
    assert login_resp.status_code == 200
    token = login_resp.json()["access_token"]

    resp = await client.get(
        "/users/me/accounts",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    assert resp.json() == []


@pytest.mark.asyncio
async def test_payment_visible_in_me_payments_after_webhook(
    client: AsyncClient, user_token, test_user, db_session: AsyncSession
):
    from app.repositories.account import AccountRepository

    accounts = await AccountRepository(db_session).get_by_user_id(test_user.id)
    account = accounts[0]

    amount_str = "250.00"
    txn_id = str(uuid.uuid4())
    sig = make_signature(account.id, amount_str, txn_id, test_user.id)

    webhook_resp = await client.post(
        "/webhook/payment",
        json={
            "transaction_id": txn_id,
            "user_id": test_user.id,
            "account_id": account.id,
            "amount": amount_str,
            "signature": sig,
        },
    )
    assert webhook_resp.status_code == 200
    assert webhook_resp.json()["status"] == "ok"

    payments_resp = await client.get(
        "/users/me/payments",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert payments_resp.status_code == 200
    payments = payments_resp.json()
    assert len(payments) == 1
    assert Decimal(str(payments[0]["amount"])) == Decimal(amount_str)
    assert payments[0]["account_id"] == account.id
