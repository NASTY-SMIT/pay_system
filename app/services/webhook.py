import hashlib
import hmac

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.repositories.account import AccountRepository
from app.repositories.payment import PaymentRepository
from app.schemas.webhook import WebhookPayload


def compute_signature(payload: WebhookPayload) -> str:
    # Конкатенация значений в алфавитном порядке ключей: account_id, amount, transaction_id, user_id
    data = (
        f"{payload.account_id}"
        f"{payload.amount}"
        f"{payload.transaction_id}"
        f"{payload.user_id}"
    )
    return hashlib.sha256(f"{data}{settings.WEBHOOK_SECRET}".encode()).hexdigest()


class WebhookService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.payment_repo = PaymentRepository(session)
        self.account_repo = AccountRepository(session)

    async def process_payment(self, payload: WebhookPayload) -> dict:
        expected = compute_signature(payload)
        if not hmac.compare_digest(expected, payload.signature):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid signature",
            )

        existing = await self.payment_repo.get_by_transaction_id(payload.transaction_id)
        if existing:
            return {"status": "already processed"}

        # Если счёт не принадлежит пользователю — создаём новый
        account = await self.account_repo.get_by_id_and_user_id(
            payload.account_id, payload.user_id
        )
        if account is None:
            account = await self.account_repo.create(user_id=payload.user_id)

        await self.payment_repo.create(
            transaction_id=payload.transaction_id,
            account_id=account.id,
            user_id=payload.user_id,
            amount=payload.amount,
        )
        await self.account_repo.add_balance(account, payload.amount)
        await self.session.commit()
        return {"status": "ok"}
