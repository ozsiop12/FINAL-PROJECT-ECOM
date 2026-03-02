from fastapi import FastAPI
from repository.database import database
from controller.user_controller import router as user_router
from controller.auth_controller import router as auth_router
from controller.customer_controller import router as customer_router
from controller.customer_favourite_item_controller import router as customer_favourite_item_router
from controller.redis_test_controller import router as redis_test_router
from controller.order_controller import router as order_router
from controller.item_controller import router as item_router
from controller.chat_controller import router as chat_router
from controller.ml_model_controller import router as ml_router

app = FastAPI()


@app.on_event("startup")
async def startup():
    await database.connect()


@app.on_event("shutdown")
async def shutdown():
    await database.disconnect()


app.include_router(auth_router)
app.include_router(user_router)
app.include_router(customer_router)
app.include_router(customer_favourite_item_router)
app.include_router(redis_test_router)
app.include_router(order_router)
app.include_router(item_router)
app.include_router(chat_router)
app.include_router(ml_router)