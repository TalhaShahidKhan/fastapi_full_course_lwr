"""
14. SQLAlchemy Delete Query (Single Delete & Bulk Delete)
=========================================================

How `delete()` and `result.rowcount` work:
------------------------------------------
1. Single Delete:
   `delete(ProductDB).where(ProductDB.id == id)`
   - Executes `DELETE FROM products WHERE id = ...` directly in SQL.

2. Bulk Delete:
   `delete(ProductDB).where(ProductDB.id.in_(data.ids))`
   - Deletes all rows whose `id` is in the provided list in a single query.

3. `result.rowcount`:
   - Tells you how many rows were actually deleted by the SQL statement
     (e.g. `0` if no matching ID existed, `1` for single delete, `N` for bulk).

Don't forget `await session.commit()` to finalize the deletion!

Run with:
    uvicorn delete_query:app --reload
"""

from datetime import datetime
from typing import List
from fastapi import FastAPI
from pydantic import BaseModel
from sqlalchemy import BigInteger, Column, DateTime, String, delete
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import declarative_base, sessionmaker

app = FastAPI(title="SQLAlchemy Delete Queries")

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
# 2. ORM Model & Pydantic Bulk Schema
# ---------------------------------------------------------------------------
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


class BulkDelete(BaseModel):
    ids: List[int]


# ---------------------------------------------------------------------------
# 3. Single Delete Endpoint
# ---------------------------------------------------------------------------
@app.delete("/product/{id}")
async def delete_product(id: int):
    """
    Deletes a single product by ID and returns the number of rows affected.
    """
    async with DB_Session() as session:
        result = await session.execute(
            delete(ProductDB).where(ProductDB.id == id)
        )
        await session.commit()
        return {
            "message": "Deleted",
            "rows_affected": result.rowcount,
        }


# ---------------------------------------------------------------------------
# 4. Bulk Delete Endpoint
# ---------------------------------------------------------------------------
@app.delete("/products/bulk")
async def bulk_delete(data: BulkDelete):
    """
    Deletes all products whose IDs are in `data.ids` in a single query.
    """
    async with DB_Session() as session:
        result = await session.execute(
            delete(ProductDB).where(ProductDB.id.in_(data.ids))
        )
        await session.commit()
        return {
            "message": "Bulk Deleted",
            "rows_affected": result.rowcount,
        }
