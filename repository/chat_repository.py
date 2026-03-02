from sqlalchemy import Table, Column, Integer, String, TIMESTAMP, MetaData, select, insert, update
from repository.database import database
from model.chat_session import ChatSession
from typing import Optional
from datetime import datetime


metadata = MetaData()

chat_sessions_table = Table(
    "chat_sessions",
    metadata,
    Column("session_id", String(50), primary_key=True),
    Column("user_id", Integer, nullable=False),
    Column("message_count", Integer, nullable=False, default=0),
    Column("created_at", TIMESTAMP, nullable=False, default=datetime.now),
)


async def get_session(session_id: str) -> Optional[ChatSession]:
    """Get a chat session by session_id"""
    query = select(chat_sessions_table).where(chat_sessions_table.c.session_id == session_id)
    result = await database.fetch_one(query)
    
    if result:
        return ChatSession(**dict(result))
    return None


async def create_session(session_id: str, user_id: int) -> ChatSession:
    """Create a new chat session"""
    query = insert(chat_sessions_table).values(
        session_id=session_id,
        user_id=user_id,
        message_count=0,
        created_at=datetime.now()
    )
    await database.execute(query)
    
    return await get_session(session_id)


async def increment_message_count(session_id: str) -> int:
    """Increment message count and return new count"""
    # Get current count
    session = await get_session(session_id)
    if not session:
        raise ValueError(f"Session {session_id} not found")
    
    new_count = session.message_count + 1
    
    # Update count
    query = update(chat_sessions_table).where(
        chat_sessions_table.c.session_id == session_id
    ).values(message_count=new_count)
    
    await database.execute(query)
    
    return new_count
