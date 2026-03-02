from typing import Optional
from pydantic import BaseModel
from sqlalchemy import Table, Column, Integer, String, Float

from repository.database import metadata


customer_order_table = Table(
    "customer_order",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("customer_id", Integer, nullable=True),
    Column("item_name", String(300), nullable=False),
    Column("price", Float, nullable=False)
)


class CustomerOrder(BaseModel):
    id: Optional[int] = None
    customer_id: Optional[int] = None
    item_name: str
    price: float


