from typing import Optional
from model.customer_favourite_item import CustomerFavouriteItem, customer_favourite_item_table
from .database import database


async def get_by_id(favourite_item_id: int) -> Optional[dict]:
    query = customer_favourite_item_table.select().where(customer_favourite_item_table.c.id == favourite_item_id)
    result = await database.fetch_one(query)
    return dict(result) if result else None


async def get_favourite_items_by_customer_id(customer_id: int) -> list[dict]:
    query = customer_favourite_item_table.select().where(customer_favourite_item_table.c.customer_id == customer_id)
    results = await database.fetch_all(query)
    return [dict(result) for result in results]


async def get_by_customer_id_and_item_id(customer_id: int, item_id: int) -> Optional[dict]:
    query = customer_favourite_item_table.select().where(
        (customer_favourite_item_table.c.customer_id == customer_id) &
        (customer_favourite_item_table.c.item_id == item_id)
    )
    result = await database.fetch_one(query)
    return dict(result) if result else None


async def create_favourite_item(favourite_item: CustomerFavouriteItem) -> int:
    query = customer_favourite_item_table.insert().values(
        customer_id=favourite_item.customer_id,
        item_id=favourite_item.item_id
    )
    async with database.transaction():
        favourite_item_id = await database.execute(query)
    return favourite_item_id


async def update_favourite_item(favourite_item_id: int, favourite_item: CustomerFavouriteItem):
    query = (
        customer_favourite_item_table.update()
        .where(customer_favourite_item_table.c.id == favourite_item_id)
        .values(
            customer_id=favourite_item.customer_id,
            item_id=favourite_item.item_id
        )
    )
    await database.execute(query)


async def delete_by_id(favourite_item_id: int):
    query = customer_favourite_item_table.delete().where(customer_favourite_item_table.c.id == favourite_item_id)
    await database.execute(query)


async def get_all() -> list[dict]:
    query = customer_favourite_item_table.select()
    results = await database.fetch_all(query)
    return [dict(result) for result in results]






