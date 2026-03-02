from typing import List, Optional
from model.item import Item
from model.item_request import ItemRequest
from model.item_response import ItemResponse
from repository import item_repository


async def get_item_by_id(item_id: int) -> Optional[ItemResponse]:
    item = await item_repository.get_item_by_id(item_id)
    if item is None:
        return None
    return ItemResponse(**dict(item))


async def get_all_items() -> List[ItemResponse]:
    items = await item_repository.get_all_items()
    return [ItemResponse(**dict(item)) for item in items]


async def search_items(
    search_terms: Optional[List[str]] = None,
    price_operator: Optional[str] = None,
    price_value: Optional[float] = None,
    stock_operator: Optional[str] = None,
    stock_value: Optional[int] = None
) -> List[ItemResponse]:
    """Search items by name terms and optional price/stock operator filters."""
    valid_operators = {"<", ">", "="}
    if price_operator and price_operator not in valid_operators:
        raise ValueError("price_operator must be one of: <, >, =")
    if stock_operator and stock_operator not in valid_operators:
        raise ValueError("stock_operator must be one of: <, >, =")

    items = await item_repository.search_items(
        search_terms=search_terms,
        price_operator=price_operator,
        price_value=price_value,
        stock_operator=stock_operator,
        stock_value=stock_value
    )
    return [ItemResponse(**dict(item)) for item in items]


async def create_item(item_request: ItemRequest) -> int:
    # Check if item with same name already exists
    existing_item = await item_repository.get_item_by_name(item_request.item_name)
    if existing_item:
        raise ValueError(f'Item with name "{item_request.item_name}" already exists')
    
    new_item = Item(
        item_name=item_request.item_name,
        price=item_request.price,
        stock_quantity=item_request.stock_quantity
    )
    return await item_repository.create_item(new_item)


async def update_item(item_id: int, item_request: ItemRequest):
    # Check if item exists
    existing_item = await item_repository.get_item_by_id(item_id)
    if not existing_item:
        raise ValueError(f'Item with id {item_id} not found')
    
    updated_item = Item(
        item_id=item_id,
        item_name=item_request.item_name,
        price=item_request.price,
        stock_quantity=item_request.stock_quantity
    )
    await item_repository.update_item(item_id, updated_item)


async def update_stock(item_id: int, quantity_change: int) -> ItemResponse:
    """Update stock by adding or subtracting quantity"""
    item = await item_repository.get_item_by_id(item_id)
    if not item:
        raise ValueError(f'Item with id {item_id} not found')
    
    new_stock = item['stock_quantity'] + quantity_change
    if new_stock < 0:
        raise ValueError('Insufficient stock')
    
    await item_repository.update_stock(item_id, new_stock)
    updated_item = await item_repository.get_item_by_id(item_id)
    return ItemResponse(**dict(updated_item))


async def delete_item(item_id: int):
    # Check if item exists
    existing_item = await item_repository.get_item_by_id(item_id)
    if not existing_item:
        raise ValueError(f'Item with id {item_id} not found')
    
    await item_repository.delete_item(item_id)
