import streamlit as st
import pandas as pd
import sys
import os
import re

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from api_helper import get_all_items, search_items, add_item_to_order, get_temp_order, create_temp_order, add_to_favourites, get_jwt_token, decode_jwt_token

st.set_page_config(
    page_title="E-Commerce Shopping",
    layout="wide"
)

# Initialize session state
if 'jwt_token' not in st.session_state:
    st.session_state['jwt_token'] = None
if 'user_id' not in st.session_state:
    st.session_state['user_id'] = None
if 'username' not in st.session_state:
    st.session_state['username'] = None
if 'first_name' not in st.session_state:
    st.session_state['first_name'] = None
if 'is_guest' not in st.session_state:
    st.session_state['is_guest'] = False
if 'guest_temp_order' not in st.session_state:
    st.session_state['guest_temp_order'] = {
        'items': [],
        'shipping_address': '',
        'total_price': 0.0,
        'status': 'TEMP'
    }

st.title("Shop")

# Search and filter section
st.subheader("Search & Filter")

col1, col2, col3 = st.columns([2, 1, 1])

with col1:
    search_terms_input = st.text_input(
        "Search by item name",
        placeholder="Enter one or more terms (e.g., sun, table)",
        help="Use commas for multiple searches. Example: sun, table"
    )

with col2:
    price_operator = st.selectbox(
        "Price Operator",
        ["Any", "<", ">", "="],
        index=0
    )
    price_value = st.number_input("Price Value", min_value=0.0, value=0.0, step=1.0)

with col3:
    stock_operator = st.selectbox(
        "Stock Operator",
        ["Any", "<", ">", "="],
        index=0
    )
    stock_value = st.number_input("Stock Value", min_value=0, value=0, step=1)

# Get items based on search
search_terms = [term.strip() for term in re.split(r"[,;]", search_terms_input) if term and term.strip()] if search_terms_input else []
has_name_filter = any(term for term in search_terms)
has_price_filter = price_operator != "Any"
has_stock_filter = stock_operator != "Any"

if has_name_filter or has_price_filter or has_stock_filter:
    items = search_items(
        search_terms=search_terms if has_name_filter else None,
        price_operator=price_operator if has_price_filter else None,
        price_value=price_value if has_price_filter else None,
        stock_operator=stock_operator if has_stock_filter else None,
        stock_value=stock_value if has_stock_filter else None
    )
else:
    items = get_all_items()

if items is None:
    st.error("Unable to load items. Please make sure the API is running.")
elif len(items) == 0:
    st.warning("🔍 No items found matching your search criteria.")
else:
    df = pd.DataFrame(items)

    if len(df) == 0:
        st.warning("🔍 No items found matching your search criteria.")
    else:
        st.success(f"Found {len(df)} item(s)")
        
        # Format display
        display_df = df.copy()
        display_df['price'] = display_df['price'].apply(lambda x: f"${x:.2f}")
        display_df = display_df.rename(columns={
            'item_id': 'ID',
            'item_name': 'Item Name',
            'price': 'Price (USD)',
            'stock_quantity': 'Stock Available'
        })
        
        # Display items as dataframe
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "ID": st.column_config.NumberColumn("ID", width="small"),
                "Item Name": st.column_config.TextColumn("Item Name", width="large"),
                "Price (USD)": st.column_config.TextColumn("Price (USD)", width="medium"),
                "Stock Available": st.column_config.NumberColumn("Stock Available", width="medium")
            }
        )
        
        # Add to favourites or order
        st.markdown("---")
        st.subheader("Quick Actions")
        
        col1, col2 = st.columns(2)
        
        with col1:
            selected_item_id = st.number_input(
                "Enter Item ID to add to cart/favourites",
                min_value=1,
                step=1,
                value=1
            )
        
        with col2:
            quantity = st.number_input("Quantity", min_value=1, value=1, step=1)
        
        action_col1, action_col2 = st.columns(2)
        
        with action_col1:
            if st.button("🛒 Add to Cart", type="primary"):
                if st.session_state['jwt_token']:
                    user_id = st.session_state['user_id']
                    token = st.session_state['jwt_token']
                    
                    # Get or create temp order
                    temp_order = get_temp_order(user_id, token)
                    
                    if not temp_order:
                        create_response = create_temp_order(user_id, token)
                        if create_response.status_code == 201:
                            temp_order = get_temp_order(user_id, token)
                    
                    if temp_order:
                        response = add_item_to_order(temp_order['order_id'], selected_item_id, quantity, token)
                        if response.status_code == 200:
                            st.success(f"Added {quantity}x item to cart!")
                        else:
                            st.error(f"Failed to add item: {response.text}")
                    else:
                        st.error("Could not create cart")
                elif st.session_state['is_guest']:
                    selected_items = [item for item in items if item['item_id'] == selected_item_id]
                    if not selected_items:
                        st.error("Item not found in current results")
                    else:
                        selected_item = selected_items[0]
                        current_qty = 0
                        for guest_item in st.session_state['guest_temp_order']['items']:
                            if guest_item['item_id'] == selected_item_id:
                                current_qty = guest_item['quantity']
                                break

                        if selected_item['stock_quantity'] < (current_qty + quantity):
                            st.error("Cannot add requested quantity. Not enough stock available.")
                        else:
                            item_updated = False
                            for guest_item in st.session_state['guest_temp_order']['items']:
                                if guest_item['item_id'] == selected_item_id:
                                    guest_item['quantity'] += quantity
                                    item_updated = True
                                    break

                            if not item_updated:
                                st.session_state['guest_temp_order']['items'].append({
                                    'item_id': selected_item['item_id'],
                                    'item_name': selected_item['item_name'],
                                    'price': selected_item['price'],
                                    'quantity': quantity
                                })

                            total_price = 0.0
                            for guest_item in st.session_state['guest_temp_order']['items']:
                                total_price += guest_item['price'] * guest_item['quantity']
                            st.session_state['guest_temp_order']['total_price'] = total_price

                            st.success(f"Added {quantity}x item to guest TEMP cart.")
                else:
                    st.warning("Please login or continue as guest to add items to cart")
        
        with action_col2:
            if st.button("⭐ Add to Favourites"):
                if st.session_state['is_guest']:
                    st.warning("Favourites are not available for guests. Please create an account.")
                elif st.session_state['jwt_token']:
                    user_id = st.session_state['user_id']
                    token = st.session_state['jwt_token']
                    
                    response = add_to_favourites(user_id, selected_item_id, token)
                    if response.status_code == 201:
                        st.success(f"Item {selected_item_id} added to favourites!")
                    elif response.status_code == 409:
                        st.warning("This item is already in your favourites!")
                    else:
                        st.error(f"Failed to add item: {response.text}")
                else:
                    st.warning("Please login to add items to favourites")

# Show login reminder for visitors
if st.session_state['jwt_token'] is None and not st.session_state['is_guest']:
    st.info("💡 **Tip:** Login or continue as guest to start shopping!")
elif st.session_state['is_guest']:
    st.info("💡 **Guest Mode:** You can build a TEMP cart, but you must log in to complete the order.")

# Sidebar
st.sidebar.header("Account")

if st.session_state['jwt_token'] is None and not st.session_state['is_guest']:
    # Quick Login Form
    st.sidebar.subheader("Quick Login")
    login_username = st.sidebar.text_input(
        "Username", 
        key="sidebar_login_username",
        placeholder="Enter your username"
    )
    login_password = st.sidebar.text_input(
        "Password", 
        type='password', 
        key="sidebar_login_password",
        placeholder="Enter your password"
    )
    
    col1, col2 = st.sidebar.columns(2)
    with col1:
        if st.sidebar.button("Login", use_container_width=True, key="sidebar_login_btn"):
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
                    st.sidebar.error("Invalid credentials")
            else:
                st.sidebar.error("Login failed")
    
    with col2:
        if st.sidebar.button("Guest", use_container_width=True, key="sidebar_guest_btn"):
            st.session_state['is_guest'] = True
            st.rerun()
    
    st.sidebar.caption("Or go to Account page to register")
    
elif st.session_state['is_guest']:
    st.sidebar.warning("Browsing as Guest")
    st.sidebar.caption("Limited features available")
    if st.sidebar.button("Exit Guest Mode"):
        st.session_state['is_guest'] = False
        st.rerun()
else:
    st.sidebar.success(f"Logged in as: **{st.session_state['first_name']}**")
    if st.sidebar.button("Logout"):
        st.session_state['jwt_token'] = None
        st.session_state['user_id'] = None
        st.session_state['username'] = None
        st.session_state['first_name'] = None
        st.session_state['is_guest'] = False
        st.rerun()

st.sidebar.markdown("---")
st.sidebar.page_link("pages/1_Account.py", label="👤 Account", icon=None)
st.sidebar.page_link("pages/2_My_Orders.py", label="📦 My Orders", icon=None)
st.sidebar.page_link("pages/3_Favourites.py", label="⭐ Favourites", icon=None)
st.sidebar.page_link("pages/4_Chat_Assistant.py", label="💬 Chat Assistant", icon=None)
