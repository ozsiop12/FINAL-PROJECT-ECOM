from typing import Optional
from pydantic import BaseModel
from sqlalchemy import Table, Column, Integer

from repository.database import metadata


customer_favourite_item_table = Table(
    "customer_favourite_item",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("customer_id", Integer, nullable=False),
    Column("item_id", Integer, nullable=False)
)


class CustomerFavouriteItem(BaseModel):
    id: Optional[int] = None
    customer_id: int
    item_id: int



