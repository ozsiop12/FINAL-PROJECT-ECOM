from config.config import config
from repository import chat_repository, item_repository
from model.chat_message_request import ChatMessageRequest
from model.chat_message_response import ChatMessageResponse
from exceptions.exception import CustomException
from fastapi import status
from typing import Optional
from openai import OpenAI, AuthenticationError, RateLimitError


async def send_chat_message(session_id: str, message: str, user_id: int) -> ChatMessageResponse:
    """
    Process a chat message and get AI response
    
    Args:
        session_id: Session identifier from frontend
        message: User's message
        user_id: Authenticated user ID
        
    Returns:
        ChatMessageResponse with AI response and remaining prompts
        
    Raises:
        CustomException if session limit reached or API error occurs
    """
    
    # Check if API key is configured
    if not config.OPENAI_API_KEY or config.OPENAI_API_KEY == "":
        raise CustomException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Chat service is not configured. Please contact administrator."
        )
    
    # Get or create session
    session = await chat_repository.get_session(session_id)
    
    if not session:
        # Create new session
        session = await chat_repository.create_session(session_id, user_id)
    
    # Check if session belongs to this user
    if session.user_id != user_id:
        raise CustomException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Session does not belong to this user"
        )
    
    # Check message limit
    if session.message_count >= config.MAX_PROMPTS_PER_SESSION:
        raise CustomException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"You've reached the maximum of {config.MAX_PROMPTS_PER_SESSION} prompts per session. Please refresh the page to start a new conversation."
        )
    
    # Get current products from database
    items = await item_repository.get_all_items()
    
    # Format products for AI context
    products_context = "Available products:\n"
    for item in items:
        products_context += f"- {item['item_name']}: ${item['price']:.2f} (Stock: {item['stock_quantity']})\n"
    
    # Prepare system prompt
    system_prompt = f"""You are a helpful shopping assistant for an e-commerce website. 
Your role is to help customers find products, answer questions about items, and provide recommendations.

IMPORTANT RULES:
1. Only answer questions related to shopping, products, orders, and the e-commerce website
2. Politely decline to answer off-topic questions and redirect to shopping-related topics
3. Base your responses ONLY on the actual products available in the database
4. Do not make up product features, prices, or availability
5. Be factual and precise - no creative or imaginative responses
6. If asked about products not in the database, politely say they're not available

{products_context}

Remember: Stay on topic (shopping only) and be factual (no imagination)."""

    try:
        # Call OpenAI API with new v1+ syntax
        client = OpenAI(api_key=config.OPENAI_API_KEY)
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": message}
            ],
            temperature=0,  # No creativity - factual responses only
            max_tokens=500
        )
        
        ai_message = response.choices[0].message.content
        
        # Increment message count
        new_count = await chat_repository.increment_message_count(session_id)
        
        # Calculate remaining prompts
        remaining = config.MAX_PROMPTS_PER_SESSION - new_count
        
        return ChatMessageResponse(
            message=ai_message,
            remaining_prompts=remaining,
            total_prompts=config.MAX_PROMPTS_PER_SESSION
        )
        
    except AuthenticationError:
        raise CustomException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Chat service authentication failed. Please contact administrator."
        )
    except RateLimitError:
        raise CustomException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Chat service is currently at capacity. Please try again later."
        )
    except Exception as e:
        raise CustomException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred while processing your message: {str(e)}"
        )


async def get_session_info(session_id: str, user_id: int) -> Optional[ChatMessageResponse]:
    """
    Get information about current session
    
    Returns:
        ChatMessageResponse with empty message and prompt counts, or None if session doesn't exist
    """
    session = await chat_repository.get_session(session_id)
    
    if not session:
        return None
    
    if session.user_id != user_id:
        raise CustomException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Session does not belong to this user"
        )
    
    remaining = config.MAX_PROMPTS_PER_SESSION - session.message_count
    
    return ChatMessageResponse(
        message="",
        remaining_prompts=remaining,
        total_prompts=config.MAX_PROMPTS_PER_SESSION
    )
