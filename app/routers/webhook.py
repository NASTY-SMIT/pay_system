from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.webhook import WebhookPayload
from app.services.webhook import WebhookService

router = APIRouter(prefix="/webhook", tags=["webhook"])


@router.post("/payment")
async def receive_payment(
    payload: WebhookPayload,
    session: AsyncSession = Depends(get_db),
) -> dict:
    service = WebhookService(session)
    return await service.process_payment(payload)
