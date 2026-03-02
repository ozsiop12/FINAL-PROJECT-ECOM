from fastapi import APIRouter, HTTPException, Query, Depends
from typing import List
from model.order_response import OrderResponse
from model.user import User
from service import order_service
from service.auth_service import validate_user

router = APIRouter(
    prefix="/order",
    tags=["order"]
)


def _extract_user_id(current_user: User) -> int:
    if isinstance(current_user, dict):
        return current_user.get("user_id")
    return getattr(current_user, "user_id", None)


async def _get_user_order_or_forbidden(order_id: int, current_user: User) -> OrderResponse:
    order = await order_service.get_order_by_id(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    current_user_id = _extract_user_id(current_user)
    if order.user_id != current_user_id:
        raise HTTPException(status_code=403, detail="Not authorized to access this order")

    return order


@router.get("/user/{user_id}", response_model=List[OrderResponse])
async def get_user_orders(user_id: int, current_user: User = Depends(validate_user)):
    """Get all orders for a user"""
    if _extract_user_id(current_user) != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to access these orders")
    return await order_service.get_user_orders(user_id)


@router.get("/user/{user_id}/temp", response_model=OrderResponse)
async def get_temp_order(user_id: int, current_user: User = Depends(validate_user)):
    """Get user's TEMP order"""
    if _extract_user_id(current_user) != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to access this TEMP order")
    order = await order_service.get_temp_order(user_id)
    if not order:
        raise HTTPException(status_code=404, detail="No TEMP order found")
    return order


@router.post("/user/{user_id}/temp", status_code=201)
async def create_temp_order(user_id: int, shipping_address: str = "", current_user: User = Depends(validate_user)):
    """Create a TEMP order for user"""
    if _extract_user_id(current_user) != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to create TEMP order for this user")
    try:
        order_id = await order_service.create_temp_order(user_id, shipping_address)
        return {"message": "TEMP order created", "order_id": order_id}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(order_id: int, current_user: User = Depends(validate_user)):
    """Get order by ID"""
    order = await _get_user_order_or_forbidden(order_id, current_user)
    return order


@router.post("/{order_id}/items")
async def add_item_to_order(
    order_id: int,
    item_id: int = Query(...),
    quantity: int = Query(1),
    current_user: User = Depends(validate_user)
):
    """Add item to order"""
    try:
        await _get_user_order_or_forbidden(order_id, current_user)
        order = await order_service.add_item_to_order(order_id, item_id, quantity)
        return {"message": "Item added to order", "order": order}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{order_id}/items/{item_id}")
async def remove_item_from_order(order_id: int, item_id: int, current_user: User = Depends(validate_user)):
    """Remove item from order"""
    try:
        await _get_user_order_or_forbidden(order_id, current_user)
        order = await order_service.remove_item_from_order(order_id, item_id)
        if order is None:
            return {"message": "Item removed and order deleted (was empty)"}
        return {"message": "Item removed from order", "order": order}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.patch("/{order_id}/address")
async def update_shipping_address(
    order_id: int,
    shipping_address: str = Query(...),
    current_user: User = Depends(validate_user)
):
    """Update order shipping address"""
    try:
        await _get_user_order_or_forbidden(order_id, current_user)
        await order_service.update_order_address(order_id, shipping_address)
        return {"message": "Shipping address updated"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/{order_id}/purchase")
async def purchase_order(order_id: int, current_user: User = Depends(validate_user)):
    """Complete purchase - change status to CLOSE and update stock"""
    try:
        await _get_user_order_or_forbidden(order_id, current_user)
        order = await order_service.purchase_order(order_id)
        return {"message": "Order purchased successfully", "order": order}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{order_id}")
async def delete_order(order_id: int, current_user: User = Depends(validate_user)):
    """Delete an order"""
    try:
        await _get_user_order_or_forbidden(order_id, current_user)
        await order_service.delete_order(order_id)
        return {"message": "Order deleted successfully"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

