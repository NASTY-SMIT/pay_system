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
async def test_webhook_two_payments_balance_accumulates(
    client: AsyncClient, test_user, db_session: AsyncSession
):
    from app.repositories.account import AccountRepository

    accounts = await AccountRepository(db_session).get_by_user_id(test_user.id)
    account = accounts[0]

    for amount_str in ("123.45", "876.55"):
        txn_id = str(uuid.uuid4())
        sig = make_signature(account.id, amount_str, txn_id, test_user.id)
        resp = await client.post(
            "/webhook/payment",
            json={
                "transaction_id": txn_id,
                "user_id": test_user.id,
                "account_id": account.id,
                "amount": amount_str,
                "signature": sig,
            },
        )
        assert resp.status_code == 200, resp.text
        assert resp.json()["status"] == "ok"

    await db_session.refresh(account)
    assert account.balance == Decimal("1000.00")


@pytest.mark.asyncio
async def test_webhook_minimum_amount(
    client: AsyncClient, test_user, db_session: AsyncSession
):
    from app.repositories.account import AccountRepository

    accounts = await AccountRepository(db_session).get_by_user_id(test_user.id)
    account = accounts[0]

    amount_str = "0.01"
    txn_id = str(uuid.uuid4())
    sig = make_signature(account.id, amount_str, txn_id, test_user.id)

    resp = await client.post(
        "/webhook/payment",
        json={
            "transaction_id": txn_id,
            "user_id": test_user.id,
            "account_id": account.id,
            "amount": amount_str,
            "signature": sig,
        },
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"

    await db_session.refresh(account)
    assert account.balance == Decimal("0.01")


@pytest.mark.asyncio
async def test_webhook_large_amount(
    client: AsyncClient, test_user, db_session: AsyncSession
):
    from app.repositories.account import AccountRepository

    accounts = await AccountRepository(db_session).get_by_user_id(test_user.id)
    account = accounts[0]

    amount_str = "999999.99"
    txn_id = str(uuid.uuid4())
    sig = make_signature(account.id, amount_str, txn_id, test_user.id)

    resp = await client.post(
        "/webhook/payment",
        json={
            "transaction_id": txn_id,
            "user_id": test_user.id,
            "account_id": account.id,
            "amount": amount_str,
            "signature": sig,
        },
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"

    await db_session.refresh(account)
    assert account.balance == Decimal("999999.99")


@pytest.mark.asyncio
async def test_webhook_empty_payload_returns_422(client: AsyncClient):
    resp = await client.post("/webhook/payment", json={})
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_webhook_missing_fields_returns_422(client: AsyncClient):
    resp = await client.post(
        "/webhook/payment",
        json={"transaction_id": str(uuid.uuid4())},
    )
    assert resp.status_code == 422
