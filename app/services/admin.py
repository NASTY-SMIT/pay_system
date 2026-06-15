from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.admin import AdminRepository
from app.schemas.auth import LoginRequest, TokenResponse
from app.services.auth import verify_password, create_access_token


class AdminService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.admin_repo = AdminRepository(session)

    async def login(self, data: LoginRequest) -> TokenResponse:
        admin = await self.admin_repo.get_by_email(data.email)
        if not admin or not verify_password(data.password, admin.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials",
            )
        token = create_access_token(sub=admin.id, sub_type="admin")
        return TokenResponse(access_token=token)
