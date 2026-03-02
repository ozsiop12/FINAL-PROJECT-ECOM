import requests
from jose import jwt


BASE_URL = "http://localhost:8001"


# User endpoints
def register_user(username, first_name, last_name, email, phone, country, city, password):
    url = f"{BASE_URL}/user/"
    payload = {
        "username": username,
        "first_name": first_name,
        "last_name": last_name,
        "email": email,
        "phone": phone,
        "country": country,
        "city": city,
        "password": password
    }
    response = requests.post(url, json=payload)
    return response


def get_jwt_token(username, password):
    url = f"{BASE_URL}/auth/token"
    form_data = {
        "username": username,
        "password": password
    }
    response = requests.post(url, data=form_data)
    if response.status_code == 200:
        return response.json().get("jwt_token")
    return None


def decode_jwt_token(token):
    """Decode JWT token to extract user information"""
    try:
        payload = jwt.decode(token, "message_app", algorithms=["HS256"])
        return {
            "username": payload.get("subject"),
            "user_id": payload.get("id"),
            "first_name": payload.get("first_name")
        }
    except:
        return None


def get_all_users(token):
    url = f"{BASE_URL}/user/"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(url, headers=headers)
    return response.json()


def delete_user(user_id, token):
    url = f"{BASE_URL}/user/{user_id}"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.delete(url, headers=headers)
    return response


# Item endpoints
def get_all_items():
    url = f"{BASE_URL}/item/"
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()
    return []


def search_items(
    search_terms=None,
    price_operator=None,
    price_value=None,
    stock_operator=None,
    stock_value=None
):
    url = f"{BASE_URL}/item/search"
    params = {}

    if search_terms:
        if isinstance(search_terms, list):
            cleaned_terms = [term.strip() for term in search_terms if term and term.strip()]
            if cleaned_terms:
                params["search_terms"] = cleaned_terms
        elif isinstance(search_terms, str) and search_terms.strip():
            params["search_term"] = search_terms.strip()

    if price_operator and price_value is not None:
        params["price_operator"] = price_operator
        params["price_value"] = price_value

    if stock_operator and stock_value is not None:
        params["stock_operator"] = stock_operator
        params["stock_value"] = stock_value

    response = requests.get(url, params=params)
    if response.status_code == 200:
        return response.json()
    return None


def get_item_by_id(item_id):
    url = f"{BASE_URL}/item/{item_id}"
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()
    return None


# Order endpoints
def get_user_orders(user_id, token):
    url = f"{BASE_URL}/order/user/{user_id}"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        return response.json()
    return []


def get_temp_order(user_id, token):
    url = f"{BASE_URL}/order/user/{user_id}/temp"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        return response.json()
    return None


def create_temp_order(user_id, token, shipping_address=""):
    url = f"{BASE_URL}/order/user/{user_id}/temp"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(url, headers=headers, params={"shipping_address": shipping_address})
    return response


def add_item_to_order(order_id, item_id, quantity, token):
    url = f"{BASE_URL}/order/{order_id}/items"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(url, headers=headers, params={"item_id": item_id, "quantity": quantity})
    return response


def remove_item_from_order(order_id, item_id, token):
    url = f"{BASE_URL}/order/{order_id}/items/{item_id}"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.delete(url, headers=headers)
    return response


def update_shipping_address(order_id, shipping_address, token):
    url = f"{BASE_URL}/order/{order_id}/address"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.patch(url, headers=headers, params={"shipping_address": shipping_address})
    return response


def purchase_order(order_id, token):
    url = f"{BASE_URL}/order/{order_id}/purchase"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(url, headers=headers)
    return response


def delete_order(order_id, token):
    url = f"{BASE_URL}/order/{order_id}"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.delete(url, headers=headers)
    return response


# Favourite endpoints
def get_user_favourites(customer_id, token):
    url = f"{BASE_URL}/customer_favourite/customer/{customer_id}"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        return response.json()
    return []


def add_to_favourites(customer_id, item_id, token):
    url = f"{BASE_URL}/customer_favourite/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "customer_id": customer_id,
        "item_id": item_id
    }
    response = requests.post(url, headers=headers, json=payload)
    return response


def remove_from_favourites(customer_id, item_id, token):
    url = f"{BASE_URL}/customer_favourite/customer/{customer_id}/item/{item_id}"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.delete(url, headers=headers)
    return response


# Chat endpoints
def send_chat_message(session_id, message, token):
    """Send a chat message to the AI assistant"""
    url = f"{BASE_URL}/chat/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "session_id": session_id,
        "message": message
    }
    response = requests.post(url, headers=headers, json=payload)
    return response


def get_chat_session_info(session_id, token):
    """Get information about current chat session (remaining prompts)"""
    url = f"{BASE_URL}/chat/session/{session_id}"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(url, headers=headers)
    return response
