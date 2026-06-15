from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.account import Account


class AccountRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, account_id: int) -> Account | None:
        result = await self.session.execute(select(Account).where(Account.id == account_id))
        return result.scalar_one_or_none()

    async def get_by_user_id(self, user_id: int) -> list[Account]:
        result = await self.session.execute(
            select(Account).where(Account.user_id == user_id)
        )
        return list(result.scalars().all())

    async def get_by_id_and_user_id(self, account_id: int, user_id: int) -> Account | None:
        result = await self.session.execute(
            select(Account).where(Account.id == account_id, Account.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def create(self, user_id: int, balance: Decimal = Decimal("0")) -> Account:
        account = Account(user_id=user_id, balance=balance)
        self.session.add(account)
        await self.session.flush()
        await self.session.refresh(account)
        return account

    async def add_balance(self, account: Account, amount: Decimal) -> Account:
        account.balance += amount
        await self.session.flush()
        await self.session.refresh(account)
        return account
