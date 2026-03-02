from datetime import timedelta, datetime
from typing import Optional

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError

from exceptions.exception import token_exception
from config.config import Config
from model.auth_response import AuthResponse
from model.user import User
from service import user_service

config = Config()
oauth2_bearer = OAuth2PasswordBearer(tokenUrl="auth/token")


async def authenticate_user(username: str, password: str) -> Optional[User]:
    """
    Authenticate user by username and password.
    Returns User object if credentials are valid, None otherwise.
    """
    user_data = await user_service.get_user_by_username(username)
    if not user_data:
        return None
    
    hashed_password = user_data.get('hashed_password') if isinstance(user_data, dict) else getattr(user_data, 'hashed_password', None)
    if not hashed_password or not user_service.verify_password(password, hashed_password):
        return None
    
    # Convert dict to User object
    if isinstance(user_data, dict):
        return User(
            user_id=user_data.get('user_id'),
            username=user_data.get('username'),
            first_name=user_data.get('first_name'),
            last_name=user_data.get('last_name'),
            email=user_data.get('email'),
            phone=user_data.get('phone'),
            country=user_data.get('country'),
            city=user_data.get('city'),
            joining_date=user_data.get('joining_date'),
            is_registered=user_data.get('is_registered', False),
            hashed_password=hashed_password
        )
    
    return user_data


async def validate_user(token: str = Depends(oauth2_bearer)):
    return await validate_user_check(token)


def create_access_token(username: str, user_id: int, first_name: str) -> AuthResponse:
    user_data = {"subject": username, "id": user_id, "first_name": first_name}
    token_expire = datetime.utcnow() + timedelta(minutes=config.TOKEN_EXPIRY_TIME)
    user_data.update({"exp": token_expire})
    token = jwt.encode(user_data, config.SECRET_KEY, config.ALGORITHM)
    return AuthResponse(jwt_token=token)


async def validate_user_check(token: str):
    try:
        payload = jwt.decode(token, config.SECRET_KEY, algorithms=[config.ALGORITHM])
        username: str = payload.get("subject")
        user_id: int = payload.get("id")
        if username is None or user_id is None:
            raise token_exception()
        else:
            return await user_service.get_user_by_id(user_id)
    except JWTError:
        raise token_exception()




