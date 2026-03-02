from typing import Optional
from datetime import date
from pydantic import BaseModel
from sqlalchemy import Table, Column, Integer, String, Float, Date, text
from repository.database import metadata
from model.order_status import OrderStatus


order_table = Table(
    "orders",
    metadata,
    Column("order_id", Integer, primary_key=True, autoincrement=True),
    Column("user_id", Integer, nullable=False),
    Column("order_date", Date, nullable=False, server_default=text('CURRENT_DATE')),
    Column("shipping_address", String(500), nullable=False, default=""),
    Column("total_price", Float, nullable=False, default=0.0),
    Column("status", String(10), nullable=False, default="TEMP"),
)


class Order(BaseModel):
    order_id: Optional[int] = None
    user_id: int
    order_date: date
    shipping_address: str
    total_price: float
    status: OrderStatus



