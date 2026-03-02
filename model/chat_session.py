from pydantic import BaseModel
from datetime import datetime


class ChatSession(BaseModel):
    """Chat session model"""
    session_id: str
    user_id: int
    message_count: int
    created_at: datetime
    
    class Config:
        from_attributes = True
