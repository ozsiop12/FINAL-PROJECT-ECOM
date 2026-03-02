import streamlit as st
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from api_helper import register_user, get_jwt_token, decode_jwt_token, delete_user

# Initialize session state
if 'jwt_token' not in st.session_state:
    st.session_state['jwt_token'] = None
if 'user_id' not in st.session_state:
    st.session_state['user_id'] = None
if 'username' not in st.session_state:
    st.session_state['username'] = None
if 'first_name' not in st.session_state:
    st.session_state['first_name'] = None
if 'show_registration_form' not in st.session_state:
    st.session_state['show_registration_form'] = False
if 'is_guest' not in st.session_state:
    st.session_state['is_guest'] = False

st.title("User Management Application")

# Show New User and Guest buttons only when NOT logged in
if not st.session_state['jwt_token'] and not st.session_state['is_guest']:
    col1, col2 = st.columns(2)
    with col1:
        if st.button("New User"):
            st.session_state.show_registration_form = not st.session_state.show_registration_form
    with col2:
        if st.button("Continue as Guest"):
            st.session_state['is_guest'] = True
            st.success("Browsing as guest! You can view and purchase items.")
            st.info("Note: You can create a TEMP order as guest, but must log in to complete purchase.")
            st.rerun()

# Registration form - only show when not logged in
if st.session_state.show_registration_form and not st.session_state['jwt_token'] and not st.session_state['is_guest']:
    st.header("Register a New User")
    username = st.text_input(
        "Username", 
        key="register_username",
        help="Username must be unique. Letters, numbers, and underscores allowed.",
        placeholder="e.g., john_doe123"
    )
    first_name = st.text_input(
        "First Name", 
        key="register_firstname",
        help="Your first name (letters only)",
        placeholder="e.g., John"
    )
    last_name = st.text_input(
        "Last Name", 
        key="register_lastname",
        help="Your last name (letters only)",
        placeholder="e.g., Doe"
    )
    email = st.text_input(
        "Email", 
        key="register_email",
        help="Must be a valid email address. Will be used for account verification.",
        placeholder="e.g., john.doe@example.com"
    )
    phone = st.text_input(
        "Phone", 
        key="register_phone", 
        value="",
        help="Your contact phone number",
        placeholder="e.g., +1234567890"
    )
    country = st.text_input(
        "Country", 
        key="register_country", 
        value="",
        help="Your country of residence",
        placeholder="e.g., United States"
    )
    city = st.text_input(
        "City", 
        key="register_city", 
        value="",
        help="Your city",
        placeholder="e.g., New York"
    )
    password = st.text_input(
        "Password", 
        type='password', 
        key="register_password",
        help="Password must be at least 8 characters long. Use a mix of letters, numbers, and symbols for security.",
        placeholder="Enter a strong password"
    )

    if st.button("Register"):
        register_response = register_user(username, first_name, last_name, email, phone, country, city, password)
        if register_response.status_code == 201:
            st.success("Registered successfully!")
            st.session_state.show_registration_form = False
        else:
            st.error(f"Failed to register: {register_response.text}")

# Sidebar for login/logout
if not st.session_state['jwt_token'] and not st.session_state['is_guest']:
    # Show login form only when not logged in
    st.sidebar.header("Existing User Login")
    login_username = st.sidebar.text_input(
        "Username", 
        key="login_username",
        placeholder="Enter your username"
    )
    login_password = st.sidebar.text_input(
        "Password", 
        type='password', 
        key="login_password",
        placeholder="Enter your password"
    )

    if st.sidebar.button("Login", use_container_width=True):
        token = get_jwt_token(login_username, login_password)
        if token:
            user_info = decode_jwt_token(token)
            if user_info:
                st.session_state['jwt_token'] = token
                st.session_state['username'] = user_info['username']
                st.session_state['first_name'] = user_info.get('first_name') or user_info['username']
                st.session_state['user_id'] = user_info['user_id']
                st.session_state['is_guest'] = False
                st.rerun()
            else:
                st.sidebar.error("Failed to decode token.")
        else:
            st.sidebar.error("Login failed. Check your credentials.")

elif st.session_state['jwt_token']:
    # Show logout button only when logged in
    st.sidebar.header(f"👤 {st.session_state['first_name']}")
    if st.sidebar.button("Logout", use_container_width=True):
        st.session_state['jwt_token'] = None
        st.session_state['user_id'] = None
        st.session_state['username'] = None
        st.session_state['first_name'] = None
        st.session_state['is_guest'] = False
        st.rerun()

# Display user info if logged in
if st.session_state['jwt_token']:
    st.write(f"Welcome, **{st.session_state['first_name']}**!")
    st.info("Navigate to the Home page to start shopping, or check your Orders and Favourites.")
    
    st.markdown("---")
    st.subheader("⚠️ Danger Zone")
    st.warning("**Delete Account**: This action cannot be undone. All your orders, favourites, and account data will be permanently deleted.")
    
    # Add confirmation checkbox
    confirm_delete = st.checkbox("I understand that this action is permanent and cannot be undone")
    
    if st.button("Delete Account", type="secondary", disabled=not confirm_delete):
        user_id = st.session_state['user_id']
        token = st.session_state['jwt_token']
        
        response = delete_user(user_id, token)
        if response.status_code == 204:
            # Clear session state
            st.session_state['jwt_token'] = None
            st.session_state['user_id'] = None
            st.session_state['username'] = None
            st.session_state['first_name'] = None
            st.session_state['is_guest'] = False
            
            st.success("Account deleted successfully. You will be redirected to the home page.")
            st.balloons()
            # Wait a moment then redirect
            import time
            time.sleep(2)
            st.rerun()
        else:
            st.error(f"Failed to delete account: {response.text}")
elif st.session_state['is_guest']:
    st.write("**Browsing as Guest**")
    st.info("You can view and purchase items. To save favourites and access full features, please register an account.")
    if st.button("Exit Guest Mode"):
        st.session_state['is_guest'] = False
        st.rerun()
else:
    st.write("Please log in or continue as guest to access shopping features.")
