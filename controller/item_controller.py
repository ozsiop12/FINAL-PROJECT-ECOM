from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from model.item_request import ItemRequest
from model.item_response import ItemResponse
from service import item_service

router = APIRouter(
    prefix="/item",
    tags=["item"]
)


@router.get("/", response_model=List[ItemResponse])
async def get_all_items() -> List[ItemResponse]:
    """Get all items"""
    return await item_service.get_all_items()


@router.get("/search", response_model=List[ItemResponse])
async def search_items(
    search_terms: Optional[List[str]] = Query(None, description="Multiple name terms (repeat query param)"),
    search_term: Optional[str] = Query(None, description="Single or comma-separated name terms"),
    price_operator: Optional[str] = Query(None, description="Price operator: <, >, ="),
    price_value: Optional[float] = Query(None, description="Price value"),
    stock_operator: Optional[str] = Query(None, description="Stock operator: <, >, ="),
    stock_value: Optional[int] = Query(None, description="Stock value")
) -> List[ItemResponse]:
    """Search items by name terms and price/stock range operators."""
    normalized_terms: List[str] = []

    if search_terms:
        normalized_terms.extend([term.strip() for term in search_terms if term and term.strip()])

    if search_term:
        normalized_terms.extend([term.strip() for term in search_term.split(",") if term and term.strip()])

    terms_for_search = normalized_terms if normalized_terms else None

    try:
        return await item_service.search_items(
            search_terms=terms_for_search,
            price_operator=price_operator,
            price_value=price_value,
            stock_operator=stock_operator,
            stock_value=stock_value
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{item_id}", response_model=ItemResponse)
async def get_item(item_id: int) -> ItemResponse:
    """Get item by ID"""
    item = await item_service.get_item_by_id(item_id)
    if not item:
        raise HTTPException(status_code=404, detail=f"Item with id {item_id} not found")
    return item


@router.post("/", status_code=201)
async def create_item(item_request: ItemRequest):
    """Create a new item"""
    try:
        item_id = await item_service.create_item(item_request)
        return {"message": "Item created successfully", "item_id": item_id}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{item_id}")
async def update_item(item_id: int, item_request: ItemRequest):
    """Update an existing item"""
    try:
        await item_service.update_item(item_id, item_request)
        return {"message": "Item updated successfully"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.patch("/{item_id}/stock")
async def update_item_stock(item_id: int, quantity_change: int = Query(..., description="Amount to add (positive) or subtract (negative) from stock")):
    """Update item stock quantity"""
    try:
        updated_item = await item_service.update_stock(item_id, quantity_change)
        return {"message": "Stock updated successfully", "item": updated_item}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{item_id}")
async def delete_item(item_id: int):
    """Delete an item"""
    try:
        await item_service.delete_item(item_id)
        return {"message": "Item deleted successfully"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
