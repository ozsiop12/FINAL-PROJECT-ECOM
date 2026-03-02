from pydantic import BaseModel


class ChatMessageResponse(BaseModel):
    """Response model for chat message"""
    message: str
    remaining_prompts: int
    total_prompts: int
