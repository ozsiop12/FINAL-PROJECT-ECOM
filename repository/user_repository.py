


from typing import List, Optional
from model.user import User, user_table
from repository.database import database


async def get_user_by_id(user_id: int) -> Optional[dict]:
    query = user_table.select().where(user_table.c.user_id == user_id)
    return await database.fetch_one(query)


async def get_user_by_email(email: str) -> Optional[dict]:
    query = user_table.select().where(user_table.c.email == email)
    return await database.fetch_one(query)


async def get_user_by_username(username: str) -> Optional[dict]:
    query = user_table.select().where(user_table.c.username == username)
    return await database.fetch_one(query)


async def get_all() -> List[dict]:
    query = user_table.select()
    return await database.fetch_all(query)


async def create_user(user: User) -> int:
    query = user_table.insert().values(
        username=user.username,
        first_name=user.first_name,
        last_name=user.last_name,
        email=user.email,
        hashed_password=user.hashed_password if hasattr(user, 'hashed_password') else '',
        phone=user.phone,
        country=user.country,
        city=user.city,
        joining_date=user.joining_date,
        is_registered=user.is_registered
    )
    return await database.execute(query)


async def update_user(user_id: int, user: User):
    query = (
        user_table.update()
        .where(user_table.c.user_id == user_id)
        .values(
            username=user.username,
            first_name=user.first_name,
            last_name=user.last_name,
            email=user.email,
            phone=user.phone,
            country=user.country,
            city=user.city,
            joining_date=user.joining_date,
            is_registered=user.is_registered,
        )
    )
    await database.execute(query)


async def delete_user(user_id: int):
    """Hard delete user - cascades to orders, order_items, and favourites"""
    query = user_table.delete().where(user_table.c.user_id == user_id)
    await database.execute(query)


async def email_exists(email: str) -> bool:
    result = await get_user_by_email(email)
    return result is not None

