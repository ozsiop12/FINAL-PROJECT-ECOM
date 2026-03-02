from typing import Optional
from pydantic import BaseModel
from sqlalchemy import Table, Column, Integer, String

from model.customer_status import CustomerStatus
from repository.database import metadata


customer_table = Table(
    "customer",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("first_name", String(300), nullable=False),
    Column("last_name", String(300), nullable=False),
    Column("email", String(300), nullable=False),
    Column("status", String(50), nullable=False)
)


class Customer(BaseModel):
    id: Optional[int] = None
    first_name: str
    last_name: str
    email: str
    status: CustomerStatus



