from pydantic import BaseModel


class ItemResponse(BaseModel):
    item_id: int
    item_name: str
    price: float
    stock_quantity: int
