import json
from typing import Optional

from model.customer import Customer, customer_table
from model.customer_status import CustomerStatus
from repository import cache_repository
from .database import database


async def get_by_id(customer_id: int) -> Optional[Customer]:
    if cache_repository.is_key_exists(str(customer_id)):
        string_customer = cache_repository.get_cache_entity(str(customer_id))
        customer_data = json.loads(string_customer)
        return Customer(**customer_data)
    else:
        query = customer_table.select().where(customer_table.c.id == customer_id)
        result = await database.fetch_one(query)
        if result:
            customer = Customer(**result)
            cache_repository.create_cache_entity(str(customer_id), customer.json())
            return customer
        else:
            return None


async def get_all() -> list[Customer]:
    query = customer_table.select()
    results = await database.fetch_all(query)
    return [Customer(**result) for result in results]


async def create_customer(customer: Customer) -> int:
    query = customer_table.insert().values(
        first_name=customer.first_name,
        last_name=customer.last_name,
        email=customer.email,
        status=customer.status.name
    )
    
    async with database.transaction():
        customer_id = await database.execute(query)
    
    customer.id = customer_id
    cache_repository.create_cache_entity(str(customer.id), customer.json())
    
    return customer.id


async def update_customer(customer_id: int, customer: Customer):
    if cache_repository.is_key_exists(str(customer_id)):
        cache_repository.update_cache_entity(str(customer_id), customer.json())

    query = (
        customer_table.update()
        .where(customer_table.c.id == customer_id)
        .values(
            first_name=customer.first_name,
            last_name=customer.last_name,
            email=customer.email,
            status=customer.status.name
        )
    )
    await database.execute(query)


async def delete_by_id(customer_id: int):
    cache_repository.remove_cache_entity(str(customer_id))
    
    query = customer_table.delete().where(customer_table.c.id == customer_id)
    await database.execute(query)


async def get_by_status(customer_status: CustomerStatus):
    query = customer_table.select().where(customer_table.c.status == customer_status.name)
    results = await database.fetch_all(query)
    return [Customer(**result) for result in results]

