from pydantic import BaseModel
from typing import List


class OrderRequest(BaseModel):
    user_id: int
    shipping_address: str
    items: List[dict]  # [{"item_id": 1, "quantity": 2}, ...]
