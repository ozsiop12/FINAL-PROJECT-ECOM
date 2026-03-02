from typing import List, Optional

from model.customer_favourite_item import CustomerFavouriteItem
from model.customer_favourite_item_request import CustomerFavouriteItemRequest
from model.customer_favourite_item_response import CustomerFavouriteItemResponse
from repository import customer_favourite_item_repository, item_repository


async def get_by_id(favourite_item_id: int) -> Optional[CustomerFavouriteItemResponse]:
    customer_favourite_item = await customer_favourite_item_repository.get_by_id(favourite_item_id)
    if customer_favourite_item is not None:
        item = await item_repository.get_item_by_id(customer_favourite_item['item_id'])
        if item is not None:
            return CustomerFavouriteItemResponse(
                id=customer_favourite_item['id'],
                customer_id=customer_favourite_item['customer_id'],
                item_id=item['item_id'],
                item_name=item['item_name'],
                price=item['price'],
                stock_quantity=item['stock_quantity']
            )
    return None


async def get_favourite_items_by_customer_id(customer_id: int) -> List[CustomerFavouriteItemResponse]:
    customer_favourite_items = await customer_favourite_item_repository.get_favourite_items_by_customer_id(customer_id)
    response_list = []
    for favourite_item in customer_favourite_items:
        item = await item_repository.get_item_by_id(favourite_item['item_id'])
        if item:
            response_list.append(CustomerFavouriteItemResponse(
                id=favourite_item['id'],
                customer_id=favourite_item['customer_id'],
                item_id=item['item_id'],
                item_name=item['item_name'],
                price=item['price'],
                stock_quantity=item['stock_quantity']
            ))
    return response_list


async def create_favourite_item(customer_favourite_item_request: CustomerFavouriteItemRequest) -> int:
    item = await item_repository.get_item_by_id(customer_favourite_item_request.item_id)
    if item is None:
        raise ValueError("Item not found")

    existing_favourite_item = await customer_favourite_item_repository.get_by_customer_id_and_item_id(
        customer_favourite_item_request.customer_id,
        customer_favourite_item_request.item_id
    )
    if existing_favourite_item is not None:
        raise ValueError("Item already in favourites")

    return await customer_favourite_item_repository.create_favourite_item(
        CustomerFavouriteItem(
            customer_id=customer_favourite_item_request.customer_id,
            item_id=customer_favourite_item_request.item_id
        )
    )


async def update_favourite_item(favourite_item_id: int, favourite_item: CustomerFavouriteItem):
    await customer_favourite_item_repository.update_favourite_item(favourite_item_id, favourite_item)


async def delete_by_id(favourite_item_id: int):
    await customer_favourite_item_repository.delete_by_id(favourite_item_id)


async def delete_by_customer_and_item(customer_id: int, item_id: int):
    """Delete favourite by customer_id and item_id"""
    favourite_item = await customer_favourite_item_repository.get_by_customer_id_and_item_id(customer_id, item_id)
    if favourite_item:
        await customer_favourite_item_repository.delete_by_id(favourite_item['id'])
        return True
    return False




