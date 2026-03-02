from fastapi import APIRouter, Depends
from starlette import status

from model.chat_message_request import ChatMessageRequest
from model.chat_message_response import ChatMessageResponse
from service import chat_service
from service.auth_service import validate_user
from model.user import User
from config.config import config

router = APIRouter(
    prefix="/chat",
    tags=["chat"]
)


@router.post("/", response_model=ChatMessageResponse, status_code=status.HTTP_200_OK)
async def send_message(
    request: ChatMessageRequest,
    current_user: User = Depends(validate_user)
):
    """
    Send a chat message and get AI response
    
    Requires authentication. Session is tracked by session_id from frontend.
    After reaching the configured session prompt limit, user must refresh page to start new session.
    """
    return await chat_service.send_chat_message(
        session_id=request.session_id,
        message=request.message,
        user_id=current_user.user_id
    )


@router.get("/session/{session_id}", response_model=ChatMessageResponse, status_code=status.HTTP_200_OK)
async def get_session(
    session_id: str,
    current_user: User = Depends(validate_user)
):
    """
    Get information about current chat session (remaining prompts)
    
    Returns None if session doesn't exist yet
    """
    result = await chat_service.get_session_info(session_id, current_user.user_id)
    
    if result is None:
        # Session doesn't exist yet - return fresh session info
        return ChatMessageResponse(
            message="",
            remaining_prompts=config.MAX_PROMPTS_PER_SESSION,
            total_prompts=config.MAX_PROMPTS_PER_SESSION
        )
    
    return result
