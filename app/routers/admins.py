from fastapi import APIRouter, Depends

from app.dependencies.auth import get_current_admin
from app.models.admin import Admin
from app.schemas.admin import AdminOut

router = APIRouter(prefix="/admins", tags=["admins"])


@router.get("/me", response_model=AdminOut)
async def get_me(current_admin: Admin = Depends(get_current_admin)) -> Admin:
    return current_admin
