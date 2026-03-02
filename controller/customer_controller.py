from fastapi import APIRouter, HTTPException

from model.customer import Customer
from typing import List

from service import customer_service

router = APIRouter(
    prefix="/customer",
    tags=["customer"]
)


@router.get("/{customer_id}", response_model=Customer)
async def get_customer(customer_id: int):
    customer = await customer_service.get_by_id(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail=f"Customer with id: {customer_id} not found")
    return customer


@router.post("/")
async def create_customer(customer: Customer):
    try:
        customer_id = await customer_service.create_customer(customer)
        return {"message": "Customer created successfully", "customer_id": customer_id}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{customer_id}")
async def update_customer(customer_id: int, customer: Customer):
    existing_customer = await customer_service.get_by_id(customer_id)
    if not existing_customer:
        raise HTTPException(
            status_code=404, detail=f"Can't update customer with id: {customer_id}, customer not found"
        )
    try:
        await customer_service.update_customer(customer_id, customer)
        return {"message": "Customer updated successfully"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{customer_id}", response_model=Customer)
async def delete_customer(customer_id: int):
    existing_customer = await customer_service.get_by_id(customer_id)
    if not existing_customer:
        raise HTTPException(status_code=404, detail=f"Customer with id: {customer_id} not found")

    await customer_service.delete_by_id(customer_id)
    return existing_customer


@router.get("/", response_model=List[Customer])
async def get_customers():
    return await customer_service.get_all()



