from pydantic import BaseModel


class ItemRequest(BaseModel):
    item_name: str
    price: float
    stock_quantity: int
