from pydantic import BaseModel
from typing import List
from datetime import date
from model.order_status import OrderStatus


class OrderItemResponse(BaseModel):
    item_id: int
    item_name: str
    price: float
    quantity: int
    subtotal: float


class OrderResponse(BaseModel):
    order_id: int
    user_id: int
    order_date: date
    shipping_address: str
    total_price: float
    status: OrderStatus
    items: List[OrderItemResponse]
