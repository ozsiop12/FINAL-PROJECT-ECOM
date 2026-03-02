from typing import Optional
from pydantic import BaseModel
from datetime import date
from sqlalchemy import Table, Column, Integer, String, Date, Boolean, UniqueConstraint, text
from repository.database import metadata



user_table = Table(
    "users",
    metadata,
    Column("user_id", Integer, primary_key=True, autoincrement=True),
    Column("username", String(300), nullable=False, default=""),
    Column("first_name", String(300), nullable=False, default=""),
    Column("last_name", String(300), nullable=False, default=""),
    Column("email", String(300), nullable=False, default=""),
    Column("hashed_password", String(500), nullable=False, default=""),
    Column("phone", String(20), nullable=False, default=""),
    Column("country", String(500), nullable=False, default=""),
    Column("city", String(500), nullable=False, default=""),
    Column("joining_date", Date, nullable=False, server_default=text('CURRENT_DATE')),
    Column("is_registered", Boolean, nullable=False, server_default=text('0')),
    Column("deleted", Boolean, nullable=False, server_default=text('0')),
    UniqueConstraint("username", name="uq_username"),
    UniqueConstraint("email", name="uq_email"),
)


class User(BaseModel):
    user_id: Optional[int]
    username: str
    first_name: str
    last_name: str
    email: str
    hashed_password: Optional[str] = None
    phone: str
    country: str
    city: str
    joining_date: date
    is_registered: bool = False