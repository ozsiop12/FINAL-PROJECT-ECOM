from typing import Optional

from pydantic import BaseModel


class CustomerFavouriteItemResponse(BaseModel):
    id: Optional[int] = None
    customer_id: int
    item_id: int
    item_name: str
    price: float
    stock_quantity: int



