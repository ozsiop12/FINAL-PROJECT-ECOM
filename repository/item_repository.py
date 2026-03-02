from typing import List, Optional
from sqlalchemy import or_
from model.item import Item, item_table
from repository.database import database


async def get_item_by_id(item_id: int) -> Optional[dict]:
    query = item_table.select().where(item_table.c.item_id == item_id)
    return await database.fetch_one(query)


async def get_item_by_name(item_name: str) -> Optional[dict]:
    query = item_table.select().where(item_table.c.item_name == item_name)
    return await database.fetch_one(query)


async def get_all_items() -> List[dict]:
    query = item_table.select()
    return await database.fetch_all(query)


def _apply_operator_filter(query, column, operator: str, value):
    if operator == "<":
        return query.where(column < value)
    if operator == ">":
        return query.where(column > value)
    return query.where(column == value)


async def search_items(
    search_terms: Optional[List[str]] = None,
    price_operator: Optional[str] = None,
    price_value: Optional[float] = None,
    stock_operator: Optional[str] = None,
    stock_value: Optional[int] = None
) -> List[dict]:
    """Search items by name terms and optional price/stock operator filters."""
    query = item_table.select()

    if search_terms:
        cleaned_terms = [term.strip() for term in search_terms if term and term.strip()]
        if cleaned_terms:
            name_filters = [item_table.c.item_name.like(f"%{term}%") for term in cleaned_terms]
            query = query.where(or_(*name_filters))

    if price_operator and price_value is not None:
        query = _apply_operator_filter(query, item_table.c.price, price_operator, price_value)

    if stock_operator and stock_value is not None:
        query = _apply_operator_filter(query, item_table.c.stock_quantity, stock_operator, stock_value)

    return await database.fetch_all(query)


async def create_item(item: Item) -> int:
    query = item_table.insert().values(
        item_name=item.item_name,
        price=item.price,
        stock_quantity=item.stock_quantity
    )
    return await database.execute(query)


async def update_item(item_id: int, item: Item):
    query = (
        item_table.update()
        .where(item_table.c.item_id == item_id)
        .values(
            item_name=item.item_name,
            price=item.price,
            stock_quantity=item.stock_quantity
        )
    )
    await database.execute(query)


async def update_stock(item_id: int, new_stock: int):
    """Update only the stock quantity for an item"""
    query = (
        item_table.update()
        .where(item_table.c.item_id == item_id)
        .values(stock_quantity=new_stock)
    )
    await database.execute(query)


async def delete_item(item_id: int):
    query = item_table.delete().where(item_table.c.item_id == item_id)
    await database.execute(query)
