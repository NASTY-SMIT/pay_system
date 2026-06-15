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
async def test_webhook_valid_payment(client: AsyncClient, test_user, db_session: AsyncSession):
    from app.repositories.account import AccountRepository

    accounts = await AccountRepository(db_session).get_by_user_id(test_user.id)
    account = accounts[0]

    txn_id = str(uuid.uuid4())
    amount = "100.00"
    sig = make_signature(account.id, amount, txn_id, test_user.id)

    resp = await client.post(
        "/webhook/payment",
        json={
            "transaction_id": txn_id,
            "user_id": test_user.id,
            "account_id": account.id,
            "amount": amount,
            "signature": sig,
        },
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"

    # проверяем что баланс реально обновился в БД
    await db_session.refresh(account)
    assert account.balance == Decimal("100.00")


@pytest.mark.asyncio
async def test_webhook_idempotency(client: AsyncClient, test_user, db_session: AsyncSession):
    from app.repositories.account import AccountRepository

    accounts = await AccountRepository(db_session).get_by_user_id(test_user.id)
    account = accounts[0]

    txn_id = str(uuid.uuid4())
    amount = "50.00"
    sig = make_signature(account.id, amount, txn_id, test_user.id)
    payload = {
        "transaction_id": txn_id,
        "user_id": test_user.id,
        "account_id": account.id,
        "amount": amount,
        "signature": sig,
    }

    resp1 = await client.post("/webhook/payment", json=payload)
    assert resp1.status_code == 200

    resp2 = await client.post("/webhook/payment", json=payload)
    assert resp2.status_code == 200
    assert resp2.json()["status"] == "already processed"

    # баланс должен быть начислен только один раз
    await db_session.refresh(account)
    assert account.balance == Decimal("50.00")


@pytest.mark.asyncio
async def test_webhook_invalid_signature(client: AsyncClient, test_user, db_session: AsyncSession):
    from app.repositories.account import AccountRepository

    accounts = await AccountRepository(db_session).get_by_user_id(test_user.id)
    account = accounts[0]

    resp = await client.post(
        "/webhook/payment",
        json={
            "transaction_id": str(uuid.uuid4()),
            "user_id": test_user.id,
            "account_id": account.id,
            "amount": "100.00",
            "signature": "invalidsignature",
        },
    )
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_webhook_wrong_account_creates_new_account(
    client: AsyncClient, test_user, db_session: AsyncSession
):
    from app.repositories.account import AccountRepository

    txn_id = str(uuid.uuid4())
    amount = "75.00"
    wrong_account_id = 99999
    sig = make_signature(wrong_account_id, amount, txn_id, test_user.id)

    resp = await client.post(
        "/webhook/payment",
        json={
            "transaction_id": txn_id,
            "user_id": test_user.id,
            "account_id": wrong_account_id,
            "amount": amount,
            "signature": sig,
        },
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"

    # для пользователя должен был создаться новый счёт
    accounts = await AccountRepository(db_session).get_by_user_id(test_user.id)
    assert len(accounts) == 2
    total_balance = sum(a.balance for a in accounts)
    assert total_balance == Decimal("75.00")
