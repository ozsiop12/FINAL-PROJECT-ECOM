from typing import Optional
from pydantic import BaseModel
from sqlalchemy import Table, Column, Integer, String, Float, text
from repository.database import metadata


item_table = Table(
    "items",
    metadata,
    Column("item_id", Integer, primary_key=True, autoincrement=True),
    Column("item_name", String(300), nullable=False),
    Column("price", Float, nullable=False),
    Column("stock_quantity", Integer, nullable=False, server_default=text('0')),
)


class Item(BaseModel):
    item_id: Optional[int] = None
    item_name: str
    price: float
    stock_quantity: int
