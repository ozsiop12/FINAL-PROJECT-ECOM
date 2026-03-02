from typing import Optional
from pydantic import BaseModel
from datetime import date


class UserProfileResponse(BaseModel):
    user_id: int
    username: str
    first_name: str
    last_name: str
    email: str
    phone: str
    country: str
    city: str
    joining_date: date
    is_registered: bool

    class Config:
        from_attributes = True


class UserLoginResponse(BaseModel):
    message: str
    user_id: int
    username: str
    email: str
    token: str