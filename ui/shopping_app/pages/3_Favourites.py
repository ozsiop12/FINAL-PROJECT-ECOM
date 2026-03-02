import streamlit as st
import pandas as pd
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from api_helper import get_user_favourites, add_to_favourites, remove_from_favourites, get_all_items

st.set_page_config(page_title="Favourites", layout="wide")

st.title("My Favourite Items")

# Initialize session state
if 'jwt_token' not in st.session_state:
    st.session_state['jwt_token'] = None
if 'is_guest' not in st.session_state:
    st.session_state['is_guest'] = False
if 'user_id' not in st.session_state:
    st.session_state['user_id'] = None

if st.session_state['is_guest']:
    st.warning("Favourites are not available in guest mode")
    st.info("Please create an account to save your favourite items!")
    st.page_link("pages/1_Account.py", label="Create Account", icon="👤")
elif st.session_state['jwt_token'] is None:
    st.warning("Please login to view your favourites")
    st.page_link("pages/1_Account.py", label="Go to Login", icon="👤")
else:
    # User is logged in
    user_id = st.session_state['user_id']
    token = st.session_state['jwt_token']
    
    st.subheader("Your Favourite Items")
    
    # Get favourites
    favourites = get_user_favourites(user_id, token)
    
    if favourites:
        # Convert to DataFrame
        df = pd.DataFrame(favourites)
        
        # Format display
        display_df = df.copy()
        display_df['price'] = display_df['price'].apply(lambda x: f"${x:.2f}")
        display_df = display_df.rename(columns={
            'item_id': 'Item ID',
            'item_name': 'Item Name',
            'price': 'Price (USD)',
            'stock_quantity': 'Stock Available'
        })
        
        # Remove the internal 'id' column (favourite_id) from display
        display_df = display_df[['Item ID', 'Item Name', 'Price (USD)', 'Stock Available']]
        
        # Display favourites
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Item ID": st.column_config.NumberColumn("Item ID", width="small"),
                "Item Name": st.column_config.TextColumn("Item Name", width="large"),
                "Price (USD)": st.column_config.TextColumn("Price (USD)", width="medium"),
                "Stock Available": st.column_config.NumberColumn("Stock Available", width="medium")
            }
        )
        
        st.markdown("---")
        st.subheader("Remove from Favourites")
        
        item_id = st.number_input(
            "Enter Item ID to remove",
            min_value=1,
            step=1,
            value=int(df['item_id'].iloc[0])
        )
        
        if st.button("🗑️ Remove from Favourites", type="secondary"):
            response = remove_from_favourites(user_id, item_id, token)
            if response.status_code == 200:
                st.success("Item removed from favourites!")
                st.rerun()
            else:
                st.error(f"Failed to remove item: {response.text}")
    else:
        st.info("You don't have any favourite items yet.")
        st.markdown("Visit the **Home** page to add items to your favourites!")
    
    # Add new favourite section
    st.markdown("---")
    st.subheader("Add New Favourite")
    
    # Get all items for reference
    all_items = get_all_items()
    if all_items:
        st.info("Browse available items below and enter the Item ID to add to favourites:")
        
        # Show items
        items_df = pd.DataFrame(all_items)
        display_items = items_df.copy()
        display_items['price'] = display_items['price'].apply(lambda x: f"${x:.2f}")
        display_items = display_items.rename(columns={
            'item_id': 'Item ID',
            'item_name': 'Item Name',
            'price': 'Price (USD)',
            'stock_quantity': 'Stock Available'
        })
        
        st.dataframe(
            display_items,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Item ID": st.column_config.NumberColumn("Item ID", width="small"),
                "Item Name": st.column_config.TextColumn("Item Name", width="large"),
                "Price (USD)": st.column_config.TextColumn("Price (USD)", width="medium"),
                "Stock Available": st.column_config.NumberColumn("Stock Available", width="medium")
            }
        )
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            new_item_id = st.number_input(
                "Enter Item ID to add to favourites",
                min_value=1,
                step=1,
                value=1
            )
        
        with col2:
            st.write("")  # Spacing
            st.write("")  # Spacing
            if st.button("⭐ Add to Favourites", type="primary"):
                response = add_to_favourites(user_id, new_item_id, token)
                if response.status_code == 201:
                    st.success(f"Item {new_item_id} added to favourites!")
                    st.rerun()
                elif response.status_code == 409:
                    st.warning("This item is already in your favourites!")
                else:
                    st.error(f"Failed to add item: {response.text}")
    else:
        st.error("Unable to load items")

