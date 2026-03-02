from pydantic import BaseModel


class ChatMessageRequest(BaseModel):
    """Request model for sending a chat message"""
    session_id: str
    message: str
