import streamlit as st
import pandas as pd
import sys
import os
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from api_helper import (
    get_user_orders, get_temp_order, add_item_to_order, 
    remove_item_from_order, update_shipping_address, purchase_order,
    get_all_items, get_item_by_id, delete_order
)

st.set_page_config(page_title="My Orders", layout="wide")

st.title("Order Management")

# Initialize session state
if 'jwt_token' not in st.session_state:
    st.session_state['jwt_token'] = None
if 'is_guest' not in st.session_state:
    st.session_state['is_guest'] = False
if 'user_id' not in st.session_state:
    st.session_state['user_id'] = None
if 'guest_temp_order' not in st.session_state:
    st.session_state['guest_temp_order'] = {
        'items': [],
        'shipping_address': '',
        'total_price': 0.0,
        'status': 'TEMP'
    }

if st.session_state['jwt_token'] is None and not st.session_state['is_guest']:
    st.warning("Please login or continue as guest to manage orders")
    st.page_link("pages/1_Account.py", label="Go to Login", icon="👤")
elif st.session_state['is_guest']:
    st.header("Guest TEMP Order")
    st.info("You can create and edit a TEMP order as a guest.")

    guest_order = st.session_state['guest_temp_order']
    guest_items = guest_order.get('items', [])

    if guest_items:
        items_data = []
        for item in guest_items:
            items_data.append({
                'Item ID': item['item_id'],
                'Item Name': item['item_name'],
                'Price': f"${item['price']:.2f}",
                'Quantity': item['quantity'],
                'Subtotal': f"${item['price'] * item['quantity']:.2f}"
            })

        st.dataframe(pd.DataFrame(items_data), use_container_width=True)

        st.subheader(f"Total: ${guest_order.get('total_price', 0.0):.2f}")

        col1, col2 = st.columns(2)
        with col1:
            item_to_remove = st.number_input("Item ID to remove", min_value=1, step=1, key="guest_remove_item_id")
            if st.button("Remove Item", key="guest_remove_btn"):
                updated_items = [item for item in guest_items if item['item_id'] != item_to_remove]
                st.session_state['guest_temp_order']['items'] = updated_items

                total_price = 0.0
                for item in updated_items:
                    total_price += item['price'] * item['quantity']
                st.session_state['guest_temp_order']['total_price'] = total_price

                st.success("Item removed from guest TEMP order")
                st.rerun()

        with col2:
            guest_address = st.text_input(
                "Shipping Address",
                value=guest_order.get('shipping_address', ''),
                key="guest_shipping_address"
            )
            if st.button("Save Address", key="guest_save_address"):
                st.session_state['guest_temp_order']['shipping_address'] = guest_address
                st.success("Guest TEMP order address updated")

        st.markdown("---")
        st.warning("You must log in to complete the order")
        if st.button("Complete Purchase", type="primary", key="guest_purchase_btn"):
            st.error("You must log in to complete the order")
            st.page_link("pages/1_Account.py", label="Login to complete order", icon="👤")
    else:
        st.info("Your guest TEMP order is empty. Add items from the Shop page.")
else:
    # User is logged in
    user_id = st.session_state['user_id']
    token = st.session_state['jwt_token']
    
    # Section 1: Current Shopping Cart (TEMP Order)
    st.header("Shopping Cart")
    
    temp_order = get_temp_order(user_id, token)
    
    if temp_order:
        st.success(f"Cart ID: {temp_order['order_id']}")
        
        # Display order items
        if temp_order.get('items') and len(temp_order['items']) > 0:
            items_data = []
            for item in temp_order['items']:
                items_data.append({
                    'Item ID': item['item_id'],
                    'Item Name': item['item_name'],
                    'Price': f"${item['price']:.2f}",
                    'Quantity': item['quantity'],
                    'Subtotal': f"${item['price'] * item['quantity']:.2f}"
                })
            
            items_df = pd.DataFrame(items_data)
            st.dataframe(items_df, use_container_width=True)
            
            st.subheader(f"Total: ${temp_order['total_price']:.2f}")
            
            # Remove item section
            st.markdown("---")
            col1, col2 = st.columns(2)
            
            with col1:
                item_to_remove = st.number_input("Item ID to remove", min_value=1, step=1, key="remove_item_id")
                if st.button("Remove Item"):
                    response = remove_item_from_order(temp_order['order_id'], item_to_remove, token)
                    if response.status_code == 200:
                        st.success("Item removed from cart!")
                        st.rerun()
                    else:
                        st.error(f"Failed to remove item: {response.text}")
            
            with col2:
                # Shipping address section
                current_address = temp_order.get('shipping_address', '')
                st.text_input("Current Shipping Address", value=current_address, disabled=True, key="current_addr")
                new_address = st.text_input("Update Shipping Address", key="new_address")
                if st.button("Update Address"):
                    if new_address:
                        response = update_shipping_address(temp_order['order_id'], new_address, token)
                        if response.status_code == 200:
                            st.success("Address updated!")
                            st.rerun()
                        else:
                            st.error(f"Failed to update address: {response.text}")
                    else:
                        st.warning("Please enter an address")
            
            # Purchase button
            st.markdown("---")
            purchase_col, delete_col = st.columns(2)

            with purchase_col:
                if st.button("Complete Purchase", type="primary"):
                    if not temp_order.get('shipping_address'):
                        st.error("Please add a shipping address before purchasing")
                    else:
                        response = purchase_order(temp_order['order_id'], token)
                        if response.status_code == 200:
                            st.success("Order purchased successfully!")
                            st.balloons()
                            st.rerun()
                        else:
                            st.error(f"Purchase failed: {response.text}")

            with delete_col:
                if st.button("Delete TEMP Order", type="secondary"):
                    response = delete_order(temp_order['order_id'], token)
                    if response.status_code == 200:
                        st.success("TEMP order deleted")
                        st.rerun()
                    else:
                        st.error(f"Delete failed: {response.text}")
        else:
            st.info("Your cart is empty")
    else:
        st.info("No active cart. Add items from the Shop page to start shopping!")
    
    # Section 2: Add items to cart
    st.markdown("---")
    st.header("Add Items to Cart")
    
    # Show available items
    all_items = get_all_items()
    if all_items:
        items_display = []
        for item in all_items:
            items_display.append({
                'ID': item['item_id'],
                'Name': item['item_name'],
                'Price': f"${item['price']:.2f}",
                'Stock': item['stock_quantity']
            })
        st.dataframe(pd.DataFrame(items_display), use_container_width=True)
    
    col1, col2 = st.columns(2)
    with col1:
        item_id_to_add = st.number_input("Item ID", min_value=1, step=1, key="add_item_id")
    with col2:
        quantity_to_add = st.number_input("Quantity", min_value=1, value=1, step=1, key="add_quantity")
    
    if st.button("Add to Cart"):
        # Check if temp order exists, if not create one first
        if not temp_order:
            create_response = add_item_to_order(0, item_id_to_add, quantity_to_add, token)
            if create_response.status_code in [200, 201]:
                st.success("Cart created and item added!")
                st.rerun()
            else:
                # Try creating temp order first
                from api_helper import create_temp_order
                create_order_response = create_temp_order(user_id, token)
                if create_order_response.status_code == 201:
                    temp_order = get_temp_order(user_id, token)
                    if temp_order:
                        response = add_item_to_order(temp_order['order_id'], item_id_to_add, quantity_to_add, token)
                        if response.status_code == 200:
                            st.success("Item added to cart!")
                            st.rerun()
                        else:
                            st.error(f"Failed to add item: {response.text}")
                else:
                    st.error("Failed to create cart")
        else:
            response = add_item_to_order(temp_order['order_id'], item_id_to_add, quantity_to_add, token)
            if response.status_code == 200:
                st.success("Item added to cart!")
                st.rerun()
            else:
                st.error(f"Failed to add item: {response.text}")
    
    # Section 3: Order History
    st.markdown("---")
    st.header("Order List")
    
    all_orders = get_user_orders(user_id, token)
    
    if all_orders:
        # TEMP first as required
        temp_orders = [o for o in all_orders if o['status'] == 'TEMP']
        close_orders = [o for o in all_orders if o['status'] == 'CLOSE']

        ordered_orders = temp_orders + close_orders

        for order in ordered_orders:
            order_date_text = order['order_date'][:10] if order.get('order_date') else 'N/A'

            if order['status'] == 'TEMP':
                st.warning("TEMP order (shown first)")
                title = f"🟡 TEMP Order #{order['order_id']} - ${order['total_price']:.2f} - {order_date_text}"
            else:
                title = f"✅ CLOSE Order #{order['order_id']} - ${order['total_price']:.2f} - {order_date_text}"

            with st.expander(title):
                st.write(f"**Status:** {order['status']}")
                st.write(f"**Shipping Address:** {order['shipping_address']}")
                st.write(f"**Total:** ${order['total_price']:.2f}")

                if order.get('items'):
                    items_data = []
                    for item in order['items']:
                        items_data.append({
                            'Item': item['item_name'],
                            'Price': f"${item['price']:.2f}",
                            'Quantity': item['quantity'],
                            'Subtotal': f"${item['price'] * item['quantity']:.2f}"
                        })
                    st.dataframe(pd.DataFrame(items_data), use_container_width=True)
    else:
        st.info("No orders yet")
