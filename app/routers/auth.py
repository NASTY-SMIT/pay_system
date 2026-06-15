from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.repositories.user import UserRepository
from app.schemas.auth import LoginRequest, TokenResponse
from app.services.auth import verify_password, create_access_token
from app.services.admin import AdminService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
async def user_login(data: LoginRequest, session: AsyncSession = Depends(get_db)) -> TokenResponse:
    user = await UserRepository(session).get_by_email(data.email)
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )
    token = create_access_token(sub=user.id, sub_type="user")
    return TokenResponse(access_token=token)


@router.post("/admin/login", response_model=TokenResponse)
async def admin_login(data: LoginRequest, session: AsyncSession = Depends(get_db)) -> TokenResponse:
    service = AdminService(session)
    return await service.login(data)
