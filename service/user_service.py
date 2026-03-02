from typing import List, Optional
from datetime import date

from passlib.context import CryptContext

from model.user import User
from model.user_request import UserRegisterRequest
from repository import user_repository

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_password_hash(password: str) -> str:
    """Hash password using bcrypt."""
    return bcrypt_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against a hashed password."""
    return bcrypt_context.verify(plain_password, hashed_password)


async def get_user_by_id(user_id) -> Optional[User]:
    return await user_repository.get_user_by_id(user_id)


async def get_user_by_username(username: str) -> Optional[dict]:
    """Get user by username from repository."""
    return await user_repository.get_user_by_username(username)


async def get_all_users() -> List[User]:
    return await user_repository.get_all()


async def get_users() -> List[User]:
    return await get_all_users()


async def create_user(user: UserRegisterRequest) -> int:
    # Uniqueness checks
    if await user_repository.email_exists(user.email):
        raise ValueError('email already exists')
    if await user_repository.get_user_by_username(user.username):
        raise ValueError('username already exists')

    # Hash password before storing
    hashed_password = get_password_hash(user.password)

    joining = getattr(user, 'joining_date', date.today())

    new_user = User(
        username=user.username,
        first_name=user.first_name,
        last_name=user.last_name,
        email=user.email,
        hashed_password=hashed_password,
        phone=user.phone,
        country=user.country,
        city=user.city,
        joining_date=joining,
        is_registered=True,
    )

    return await user_repository.create_user(new_user)


async def update_user(user_id: int, user: User):
    return await user_repository.update_user(user_id, user)


async def delete_user(user_id: int):
    # Soft-unregister / soft-delete in repository
    return await user_repository.delete_user(user_id)

