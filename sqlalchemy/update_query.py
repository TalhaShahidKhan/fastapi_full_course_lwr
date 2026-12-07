"""
13. SQLAlchemy Update Query (Single Update & Bulk Update)
=========================================================

Two ways to update rows using SQLAlchemy's `update()` statement:
----------------------------------------------------------------
1. Single Update:
   `update(ProductDB).where(ProductDB.id == id).values(name=..., price=...)`
   - Directly sends an `UPDATE products SET ... WHERE id = ...` SQL statement
     without needing to fetch the row into Python memory first.

2. Bulk Update:
   `await session.execute(update(ProductDB), [p.model_dump() for p in products])`
   - Passes a list of dictionaries where each dictionary includes the primary
     key (`id`) plus the columns to update. SQLAlchemy batches the updates
     efficiently by primary key!

Don't forget `await session.commit()` to save the changes!

Run with:
    uvicorn update_query:app --reload
"""

from datetime import datetime
from typing import List
from fastapi import FastAPI
from pydantic import BaseModel
from sqlalchemy import BigInteger, Column, DateTime, String, update
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import declarative_base, sessionmaker

app = FastAPI(title="SQLAlchemy Update Queries")

# ---------------------------------------------------------------------------
# 1. Database Connection & Async Session
# ---------------------------------------------------------------------------
DATABASE_URL = "postgresql+asyncpg://rabbilhasan:@localhost:5432/sales_db"
engine = create_async_engine(DATABASE_URL)

DB_Session = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


# ---------------------------------------------------------------------------
# 2. Pydantic Schema & ORM Model
# ---------------------------------------------------------------------------
class ProductUpdate(BaseModel):
    id: int
    name: str
    price: str
    unit: str


DBModel = declarative_base()


class ProductDB(DBModel):
    __tablename__ = "products"

    id = Column(BigInteger, primary_key=True, index=True)
    name = Column(String(100))
    price = Column(String(50))
    unit = Column(String(50))
    img_url = Column(String(100))
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now)


# ---------------------------------------------------------------------------
# 3. Single Update Endpoint
# ---------------------------------------------------------------------------
@app.put("/product/{id}")
async def update_product(id: int, data: ProductUpdate):
    """
    Updates `name` and `price` for a single product matching `id`.
    """
    async with DB_Session() as session:
        await session.execute(
            update(ProductDB)
            .where(ProductDB.id == id)
            .values(
                name=data.name,
                price=data.price,
            )
        )
        await session.commit()
        return {"message": "Updated"}


# ---------------------------------------------------------------------------
# 4. Bulk Update Endpoint
# ---------------------------------------------------------------------------
@app.put("/products/bulk")
async def bulk_update(products: List[ProductUpdate]):
    """
    Updates multiple products in one call. Each dictionary in the list must
    include the primary key `id` so SQLAlchemy knows which row to update.
    """
    async with DB_Session() as session:
        await session.execute(
            update(ProductDB),
            [p.model_dump() for p in products],
        )
        await session.commit()
        return {"message": "Bulk Updated"}
