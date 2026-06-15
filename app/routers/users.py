from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.repositories.payment import PaymentRepository
from app.schemas.account import AccountOut
from app.schemas.payment import PaymentOut
from app.schemas.user import UserOut
from app.services.user import UserService

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserOut)
async def get_me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.get("/me/accounts", response_model=list[AccountOut])
async def get_my_accounts(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> list:
    service = UserService(session)
    return await service.get_accounts(current_user.id)


@router.get("/me/payments", response_model=list[PaymentOut])
async def get_my_payments(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> list:
    return await PaymentRepository(session).get_by_user_id(current_user.id)
