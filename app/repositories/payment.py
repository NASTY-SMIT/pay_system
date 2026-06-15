import uuid
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.payment import Payment


class PaymentRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_transaction_id(self, transaction_id: uuid.UUID) -> Payment | None:
        result = await self.session.execute(
            select(Payment).where(Payment.transaction_id == transaction_id)
        )
        return result.scalar_one_or_none()

    async def get_by_user_id(self, user_id: int) -> list[Payment]:
        result = await self.session.execute(
            select(Payment).where(Payment.user_id == user_id)
        )
        return list(result.scalars().all())

    async def create(
        self,
        transaction_id: uuid.UUID,
        account_id: int,
        user_id: int,
        amount: Decimal,
    ) -> Payment:
        payment = Payment(
            transaction_id=transaction_id,
            account_id=account_id,
            user_id=user_id,
            amount=amount,
        )
        self.session.add(payment)
        await self.session.flush()
        await self.session.refresh(payment)
        return payment
