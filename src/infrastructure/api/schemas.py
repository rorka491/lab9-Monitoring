import uuid
from pydantic import BaseModel, Field
from src.domain.enums import OrderStatus
from src.domain.menu import MAX_QUANTITY, MIN_QUANTITY



class OrderCreateRequest(BaseModel):
    drink: str
    quantity: int = Field(ge=MIN_QUANTITY, le=MAX_QUANTITY)


class OrderResponse(BaseModel):

    id: uuid.UUID
    drink: str
    quantity: int
    total: int
    status: OrderStatus