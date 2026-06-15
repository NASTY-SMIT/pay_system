from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, ConfigDict
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies.auth import get_current_admin
from app.models.admin import Admin
from app.schemas.account import AccountOut
from app.schemas.user import UserCreate, UserOut, UserUpdate
from app.services.user import UserService


class UserWithAccountsOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    full_name: str
    accounts: list[AccountOut]


router = APIRouter(tags=["admin-users"])


@router.post("/users", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def create_user(
    data: UserCreate,
    session: AsyncSession = Depends(get_db),
    _: Admin = Depends(get_current_admin),
) -> UserOut:
    service = UserService(session)
    return await service.create_user(data)


@router.get("/users", response_model=list[UserWithAccountsOut])
async def list_users(
    session: AsyncSession = Depends(get_db),
    _: Admin = Depends(get_current_admin),
) -> list:
    service = UserService(session)
    return await service.get_all_with_accounts()


@router.patch("/users/{user_id}", response_model=UserOut)
async def update_user(
    user_id: int,
    data: UserUpdate,
    session: AsyncSession = Depends(get_db),
    _: Admin = Depends(get_current_admin),
) -> UserOut:
    service = UserService(session)
    return await service.update_user(user_id, data)


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int,
    session: AsyncSession = Depends(get_db),
    _: Admin = Depends(get_current_admin),
) -> None:
    service = UserService(session)
    await service.delete_user(user_id)
