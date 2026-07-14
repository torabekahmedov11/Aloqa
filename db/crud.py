from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from .models import Price, Example, Order
from db.database import AsyncSessionLocal

# --- Prices ---
async def get_all_prices():
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Price).order_by(Price.sort_order))
        return result.scalars().all()

async def add_price(title: str, description: str = None, sort_order: int = 0):
    async with AsyncSessionLocal() as session:
        new_price = Price(title=title, description=description, sort_order=sort_order)
        session.add(new_price)
        await session.commit()
        return new_price

async def delete_price(price_id: int):
    async with AsyncSessionLocal() as session:
        await session.execute(delete(Price).where(Price.id == price_id))
        await session.commit()

# --- Examples ---
async def get_all_examples():
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Example).order_by(Example.sort_order))
        return result.scalars().all()

async def add_example(title: str, description: str = None, link: str = None, sort_order: int = 0):
    async with AsyncSessionLocal() as session:
        new_example = Example(title=title, description=description, link=link, sort_order=sort_order)
        session.add(new_example)
        await session.commit()
        return new_example

async def delete_example(example_id: int):
    async with AsyncSessionLocal() as session:
        await session.execute(delete(Example).where(Example.id == example_id))
        await session.commit()

# --- Orders ---
async def add_order(user_id: int, username: str, name: str, description: str, budget: str):
    async with AsyncSessionLocal() as session:
        new_order = Order(user_id=user_id, username=username, name=name, description=description, budget=budget)
        session.add(new_order)
        await session.commit()
        return new_order

async def get_last_orders(limit: int = 10):
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Order).order_by(Order.created_at.desc()).limit(limit))
        return result.scalars().all()
