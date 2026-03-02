from typing import List, Optional
from model.order import Order, order_table
from model.order_item import OrderItem, order_item_table
from model.order_status import OrderStatus
from repository.database import database


async def get_order_by_id(order_id: int) -> Optional[dict]:
    query = order_table.select().where(order_table.c.order_id == order_id)
    return await database.fetch_one(query)


async def get_orders_by_user_id(user_id: int) -> List[dict]:
    """Get all orders for a specific user"""
    query = order_table.select().where(order_table.c.user_id == user_id).order_by(order_table.c.order_date.desc())
    return await database.fetch_all(query)


async def get_temp_order_by_user_id(user_id: int) -> Optional[dict]:
    """Get the TEMP order for a user (should only be one)"""
    query = order_table.select().where(
        (order_table.c.user_id == user_id) & 
        (order_table.c.status == OrderStatus.TEMP.value)
    )
    return await database.fetch_one(query)


async def create_order(order: Order) -> int:
    query = order_table.insert().values(
        user_id=order.user_id,
        order_date=order.order_date,
        shipping_address=order.shipping_address,
        total_price=order.total_price,
        status=order.status.value
    )
    return await database.execute(query)


async def update_order(order_id: int, order: Order):
    query = (
        order_table.update()
        .where(order_table.c.order_id == order_id)
        .values(
            shipping_address=order.shipping_address,
            total_price=order.total_price,
            status=order.status.value
        )
    )
    await database.execute(query)


async def delete_order(order_id: int):
    query = order_table.delete().where(order_table.c.order_id == order_id)
    await database.execute(query)


# OrderItem operations
async def get_order_items(order_id: int) -> List[dict]:
    """Get all items in an order"""
    query = order_item_table.select().where(order_item_table.c.order_id == order_id)
    return await database.fetch_all(query)


async def add_order_item(order_item: OrderItem) -> int:
    """Add an item to an order"""
    query = order_item_table.insert().values(
        order_id=order_item.order_id,
        item_id=order_item.item_id,
        quantity=order_item.quantity
    )
    return await database.execute(query)


async def update_order_item_quantity(order_id: int, item_id: int, quantity: int):
    """Update the quantity of an item in an order"""
    query = (
        order_item_table.update()
        .where(
            (order_item_table.c.order_id == order_id) &
            (order_item_table.c.item_id == item_id)
        )
        .values(quantity=quantity)
    )
    await database.execute(query)


async def remove_order_item(order_id: int, item_id: int):
    """Remove an item from an order"""
    query = order_item_table.delete().where(
        (order_item_table.c.order_id == order_id) &
        (order_item_table.c.item_id == item_id)
    )
    await database.execute(query)


async def get_order_item(order_id: int, item_id: int) -> Optional[dict]:
    """Check if an item exists in an order"""
    query = order_item_table.select().where(
        (order_item_table.c.order_id == order_id) &
        (order_item_table.c.item_id == item_id)
    )
    return await database.fetch_one(query)
