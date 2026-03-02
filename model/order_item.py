from typing import Optional
from pydantic import BaseModel
from sqlalchemy import Table, Column, Integer, ForeignKey
from repository.database import metadata


order_item_table = Table(
    "order_items",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("order_id", Integer, nullable=False),
    Column("item_id", Integer, nullable=False),
    Column("quantity", Integer, nullable=False, default=1),
)


class OrderItem(BaseModel):
    id: Optional[int] = None
    order_id: int
    item_id: int
    quantity: int
