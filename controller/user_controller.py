from starlette import status
from fastapi import APIRouter, HTTPException
from typing import List

from model.user import User
from model.user_request import UserRequest, UserRegisterRequest
from model.user_response import UserProfileResponse
from service import user_service


router = APIRouter(
    prefix="/user",
    tags=['user']
)

@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_user(user: UserRegisterRequest):
    try:
        user_id = await user_service.create_user(user)
        return {"message": "User registered successfully", "user_id": user_id}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

@router.get('/{user_id}', response_model=UserProfileResponse)
async def get_user_by_id(user_id: int):
    user = await user_service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user

@router.get("/", response_model=List[UserProfileResponse])
async def get_users():
    return await user_service.get_users()

@router.put("/{user_id}", response_model=UserProfileResponse)
async def update_user(user_id: int, user: UserRequest):
    try:
        await user_service.update_user(user_id, user)
        updated = await user_service.get_user_by_id(user_id)
        if not updated:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        return updated
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: int):
    try:
        await user_service.delete_user(user_id)
        return None
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))