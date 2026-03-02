from fastapi import APIRouter, Depends
from starlette import status
from service import ml_model_service
from service.auth_service import validate_user
from model.user import User

router = APIRouter(
    prefix="/ml",
    tags=["ml_model"]
)


@router.get("/model/info", status_code=status.HTTP_200_OK)
async def get_model_info():
    """
    Get information about the trained ML model
    
    Returns model type, features, metrics, and dataset information
    """
    return await ml_model_service.get_model_info()


@router.get("/predict/user/{user_id}", status_code=status.HTTP_200_OK)
async def predict_user_spending(
    user_id: int,
    current_user: User = Depends(validate_user)
):
    """
    Predict total spending for a specific user
    
    Extracts features from user's purchased (CLOSE) order history and returns prediction
    from the trained Linear Regression model
    
    Requires authentication
    """
    return await ml_model_service.predict_user_spending(user_id)


@router.get("/predict/me", status_code=status.HTTP_200_OK)
async def predict_my_spending(current_user: User = Depends(validate_user)):
    """
    Predict total spending for the currently authenticated user
    based on purchased (CLOSE) orders
    
    Requires authentication
    """
    return await ml_model_service.predict_user_spending(current_user.user_id)
