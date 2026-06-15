import uuid
from decimal import Decimal

from pydantic import BaseModel


class WebhookPayload(BaseModel):
    transaction_id: uuid.UUID
    user_id: int
    account_id: int
    amount: Decimal
    signature: str
