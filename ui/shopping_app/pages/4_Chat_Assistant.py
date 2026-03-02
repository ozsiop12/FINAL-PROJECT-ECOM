import streamlit as st
import sys
import os
import uuid

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from api_helper import send_chat_message, get_chat_session_info, decode_jwt_token

# Initialize session state
if 'jwt_token' not in st.session_state:
    st.session_state['jwt_token'] = None
if 'is_guest' not in st.session_state:
    st.session_state['is_guest'] = False
if 'chat_session_id' not in st.session_state:
    # Generate unique session ID for this page load
    st.session_state['chat_session_id'] = str(uuid.uuid4())
if 'chat_messages' not in st.session_state:
    st.session_state['chat_messages'] = []
if 'remaining_prompts' not in st.session_state:
    st.session_state['remaining_prompts'] = 5

st.title("🤖 Chat Assistant")

# Help section at top
with st.expander("ℹ️ How to use Chat Assistant"):
    st.markdown("""
    **What can I ask?**
    - "What products do you have?"
    - "Show me items under $50"
    - "Do you have any wireless headphones?"
    - "What's in stock right now?"
    - "Recommend something for fitness"
    
    **Important:**
    - You get **5 prompts per session**
    - Refresh the page (F5) to get 5 more prompts (conversation history will be lost)
    - I only answer questions about products and shopping
    - All product information is based on our current inventory
    """)

# Check if user is logged in
if not st.session_state.get('jwt_token') or st.session_state.get('is_guest'):
    st.warning("⚠️ Please create an account to use the Chat Assistant")
    st.info("You need to be logged in to chat with our AI assistant. Please go to the Account page to create an account or log in.")
    st.stop()

# User is logged in, show chat interface
token = st.session_state['jwt_token']
session_id = st.session_state['chat_session_id']

# Get session info to display remaining prompts
try:
    session_response = get_chat_session_info(session_id, token)
    if session_response.status_code == 200:
        session_data = session_response.json()
        st.session_state['remaining_prompts'] = session_data.get('remaining_prompts', 5)
except:
    pass

# Display header with prompt counter
col1, col2 = st.columns([3, 1])
with col1:
    st.subheader("Ask about our products!")
with col2:
    remaining = st.session_state.get('remaining_prompts', 5)
    if remaining > 0:
        st.info(f"💬 {remaining}/5 prompts")
    else:
        st.error(f"💬 {remaining}/5 prompts")

st.markdown("---")

# Display chat messages
if st.session_state['chat_messages']:
    for msg in st.session_state['chat_messages']:
        if msg['role'] == 'user':
            with st.chat_message("user"):
                st.write(msg['content'])
        else:
            with st.chat_message("assistant"):
                st.write(msg['content'])
else:
    st.info("👋 Hello! I'm your shopping assistant. Ask me about our products, get recommendations, or learn more about items in our store!")

# Chat input
if st.session_state.get('remaining_prompts', 5) > 0:
    user_input = st.chat_input("Type your message here...")
    
    if user_input:
        # Add user message to chat immediately
        st.session_state['chat_messages'].append({
            'role': 'user',
            'content': user_input
        })
        
        # Display user message
        with st.chat_message("user"):
            st.write(user_input)
        
        # Show thinking indicator
        with st.chat_message("assistant"):
            with st.spinner("🤔 Thinking..."):
                # Send to backend
                try:
                    response = send_chat_message(session_id, user_input, token)
                    
                    if response.status_code == 200:
                        data = response.json()
                        ai_message = data.get('message', '')
                        remaining = data.get('remaining_prompts', 0)
                        
                        # Add AI response to chat
                        st.session_state['chat_messages'].append({
                            'role': 'assistant',
                            'content': ai_message
                        })
                        
                        # Update remaining prompts
                        st.session_state['remaining_prompts'] = remaining
                        
                        st.rerun()
                    elif response.status_code == 429:
                        # Too many requests - limit reached
                        error_data = response.json()
                        st.error(error_data.get('detail', 'Prompt limit reached'))
                        st.session_state['remaining_prompts'] = 0
                    elif response.status_code == 503:
                        # Service unavailable - API key not set
                        error_data = response.json()
                        st.error(f"⚠️ {error_data.get('detail', 'Chat service is not available')}")
                    else:
                        error_data = response.json()
                        st.error(f"Error: {error_data.get('detail', 'An error occurred')}")
                except Exception as e:
                    st.error(f"Error connecting to chat service: {str(e)}")
else:
    # Limit reached
    st.warning("🔄 You've used all 5 prompts for this session.")
    st.info("**Refresh the page (F5) to start a new conversation with 5 fresh prompts.**")
    st.markdown("*Note: Refreshing will clear your conversation history.*")

