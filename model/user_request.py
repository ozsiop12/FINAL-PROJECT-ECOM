
from datetime import date
from pydantic import BaseModel


class UserRegisterRequest(BaseModel):
    username: str
    first_name: str
    last_name: str
    email: str
    password: str
    phone: str
    country: str
    city: str


class UserLoginRequest(BaseModel):
    username: str
    password: str


class UserRequest(BaseModel):
    first_name: str
    last_name: str
    email: str
    phone: str
    country: str
    city: str
    # `is_registered` is server-controlled and must not be accepted from clients.