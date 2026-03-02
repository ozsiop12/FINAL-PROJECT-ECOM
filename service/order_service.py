from typing import List, Optional
from datetime import date
from model.order import Order
from model.order_item import OrderItem
from model.order_status import OrderStatus
from model.order_request import OrderRequest
from model.order_response import OrderResponse, OrderItemResponse
from repository import order_repository, item_repository


async def get_order_by_id(order_id: int) -> Optional[OrderResponse]:
    """Get order with its items"""
    order = await order_repository.get_order_by_id(order_id)
    if not order:
        return None
    
    # Get order items
    order_items = await order_repository.get_order_items(order_id)
    
    # Build response with item details
    items_response = []
    for order_item in order_items:
        item = await item_repository.get_item_by_id(order_item['item_id'])
        if item:
            items_response.append(OrderItemResponse(
                item_id=item['item_id'],
                item_name=item['item_name'],
                price=item['price'],
                quantity=order_item['quantity'],
                subtotal=item['price'] * order_item['quantity']
            ))
    
    return OrderResponse(
        order_id=order['order_id'],
        user_id=order['user_id'],
        order_date=order['order_date'],
        shipping_address=order['shipping_address'],
        total_price=order['total_price'],
        status=OrderStatus(order['status']),
        items=items_response
    )


async def get_user_orders(user_id: int) -> List[OrderResponse]:
    """Get all orders for a user"""
    orders = await order_repository.get_orders_by_user_id(user_id)
    
    result = []
    for order_data in orders:
        order_response = await get_order_by_id(order_data['order_id'])
        if order_response:
            result.append(order_response)
    
    return result


async def get_temp_order(user_id: int) -> Optional[OrderResponse]:
    """Get user's TEMP order"""
    order = await order_repository.get_temp_order_by_user_id(user_id)
    if not order:
        return None
    return await get_order_by_id(order['order_id'])


async def create_temp_order(user_id: int, shipping_address: str = "") -> int:
    """Create a new TEMP order for a user"""
    # Check if user already has a TEMP order
    existing_temp = await order_repository.get_temp_order_by_user_id(user_id)
    if existing_temp:
        raise ValueError("User already has a TEMP order")
    
    new_order = Order(
        user_id=user_id,
        order_date=date.today(),
        shipping_address=shipping_address,
        total_price=0.0,
        status=OrderStatus.TEMP
    )
    return await order_repository.create_order(new_order)


async def add_item_to_order(order_id: int, item_id: int, quantity: int = 1) -> OrderResponse:
    """Add or update item in order"""
    if quantity <= 0:
        raise ValueError("Quantity must be greater than 0")

    # Validate order exists and is TEMP
    order = await order_repository.get_order_by_id(order_id)
    if not order:
        raise ValueError(f"Order {order_id} not found")
    if order['status'] != OrderStatus.TEMP.value:
        raise ValueError("Can only modify TEMP orders")
    
    # Validate item exists and has stock
    item = await item_repository.get_item_by_id(item_id)
    if not item:
        raise ValueError(f"Item {item_id} not found")
    if item['stock_quantity'] < quantity:
        raise ValueError(f"Insufficient stock for item {item['item_name']}")
    
    # Check if item already in order
    existing_order_item = await order_repository.get_order_item(order_id, item_id)
    
    if existing_order_item:
        # Update quantity
        new_quantity = existing_order_item['quantity'] + quantity
        if new_quantity <= 0:
            raise ValueError("Resulting quantity must be greater than 0")
        if item['stock_quantity'] < new_quantity:
            raise ValueError(f"Insufficient stock for item {item['item_name']}")
        await order_repository.update_order_item_quantity(order_id, item_id, new_quantity)
    else:
        # Add new item
        order_item = OrderItem(
            order_id=order_id,
            item_id=item_id,
            quantity=quantity
        )
        await order_repository.add_order_item(order_item)
    
    # Recalculate total price
    await recalculate_order_total(order_id)
    
    return await get_order_by_id(order_id)


async def remove_item_from_order(order_id: int, item_id: int) -> Optional[OrderResponse]:
    """Remove item from order"""
    # Validate order exists and is TEMP
    order = await order_repository.get_order_by_id(order_id)
    if not order:
        raise ValueError(f"Order {order_id} not found")
    if order['status'] != OrderStatus.TEMP.value:
        raise ValueError("Can only modify TEMP orders")
    
    # Remove item
    await order_repository.remove_order_item(order_id, item_id)
    
    # Check if order is now empty
    order_items = await order_repository.get_order_items(order_id)
    if not order_items:
        # Delete empty order
        await order_repository.delete_order(order_id)
        return None
    
    # Recalculate total price
    await recalculate_order_total(order_id)
    
    return await get_order_by_id(order_id)


async def update_order_address(order_id: int, shipping_address: str):
    """Update shipping address"""
    order = await order_repository.get_order_by_id(order_id)
    if not order:
        raise ValueError(f"Order {order_id} not found")
    
    order_obj = Order(
        order_id=order['order_id'],
        user_id=order['user_id'],
        order_date=order['order_date'],
        shipping_address=shipping_address,
        total_price=order['total_price'],
        status=OrderStatus(order['status'])
    )
    await order_repository.update_order(order_id, order_obj)


async def purchase_order(order_id: int) -> OrderResponse:
    """Complete purchase: change status to CLOSE and update stock"""
    order = await order_repository.get_order_by_id(order_id)
    if not order:
        raise ValueError(f"Order {order_id} not found")
    if order['status'] != OrderStatus.TEMP.value:
        raise ValueError("Can only purchase TEMP orders")
    if not order['shipping_address'] or not str(order['shipping_address']).strip():
        raise ValueError("Shipping address is required before purchasing")
    
    # Get order items and update stock
    order_items = await order_repository.get_order_items(order_id)
    if not order_items:
        raise ValueError("Cannot purchase an empty order")

    for order_item in order_items:
        if order_item['quantity'] <= 0:
            raise ValueError(f"Invalid quantity for item ID {order_item['item_id']}")

        # Decrease stock
        item = await item_repository.get_item_by_id(order_item['item_id'])
        if item['stock_quantity'] < order_item['quantity']:
            raise ValueError(f"Insufficient stock for item ID {order_item['item_id']}")
        
        await item_repository.update_stock(order_item['item_id'], item['stock_quantity'] - order_item['quantity'])
    
    # Update order status to CLOSE
    order_obj = Order(
        order_id=order['order_id'],
        user_id=order['user_id'],
        order_date=order['order_date'],
        shipping_address=order['shipping_address'],
        total_price=order['total_price'],
        status=OrderStatus.CLOSE
    )
    await order_repository.update_order(order_id, order_obj)
    
    return await get_order_by_id(order_id)


async def recalculate_order_total(order_id: int):
    """Recalculate order total price based on items"""
    order_items = await order_repository.get_order_items(order_id)
    
    total = 0.0
    for order_item in order_items:
        item = await item_repository.get_item_by_id(order_item['item_id'])
        if item:
            total += item['price'] * order_item['quantity']
    
    order = await order_repository.get_order_by_id(order_id)
    order_obj = Order(
        order_id=order['order_id'],
        user_id=order['user_id'],
        order_date=order['order_date'],
        shipping_address=order['shipping_address'],
        total_price=total,
        status=OrderStatus(order['status'])
    )
    await order_repository.update_order(order_id, order_obj)


async def delete_order(order_id: int):
    """Delete an order (admin function)"""
    order = await order_repository.get_order_by_id(order_id)
    if not order:
        raise ValueError(f"Order {order_id} not found")
    
    await order_repository.delete_order(order_id)
