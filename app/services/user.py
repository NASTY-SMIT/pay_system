from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.repositories.account import AccountRepository
from app.repositories.user import UserRepository
from app.schemas.user import UserCreate, UserUpdate
from app.services.auth import hash_password


class UserService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.user_repo = UserRepository(session)
        self.account_repo = AccountRepository(session)

    async def create_user(self, data: UserCreate) -> User:
        existing = await self.user_repo.get_by_email(data.email)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered",
            )
        user = await self.user_repo.create(
            email=data.email,
            password_hash=hash_password(data.password),
            full_name=data.full_name,
        )
        await self.account_repo.create(user_id=user.id)
        await self.session.commit()
        return user

    async def get_all_with_accounts(self) -> list[User]:
        return await self.user_repo.get_all_with_accounts()

    async def update_user(self, user_id: int, data: UserUpdate) -> User:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        updates = {}
        if data.email is not None:
            existing = await self.user_repo.get_by_email(data.email)
            if existing and existing.id != user_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already taken",
                )
            updates["email"] = data.email
        if data.full_name is not None:
            updates["full_name"] = data.full_name
        if data.password is not None:
            updates["password_hash"] = hash_password(data.password)

        user = await self.user_repo.update(user, **updates)
        await self.session.commit()
        return user

    async def delete_user(self, user_id: int) -> None:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        await self.user_repo.delete(user)
        await self.session.commit()

    async def get_accounts(self, user_id: int):
        return await self.account_repo.get_by_user_id(user_id)
