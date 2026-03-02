from fastapi import HTTPException
from starlette import status


class CustomException(HTTPException):
    """Custom exception that extends FastAPI's HTTPException"""
    def __init__(self, status_code: int, detail: str):
        super().__init__(status_code=status_code, detail=detail)


def token_exception():
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="The token provided is invalid"
    )
    return credentials_exception


def user_credentials_exception():
    token_exception_response = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Incorrect username or password"
    )
    return token_exception_response



