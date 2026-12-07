"""
10. SQLAlchemy Aggregation Queries
==================================

How SQL aggregate functions work in SQLAlchemy:
-----------------------------------------------
SQLAlchemy provides `func` to call SQL aggregate functions directly:
- `func.count(...)` : Total number of rows
- `func.max(...)`   : Maximum value
- `func.min(...)`   : Minimum value
- `func.avg(...)`   : Average value
- `func.sum(...)`   : Sum of all values

Why `cast(ProductDB.price, Numeric)`?
- Because `price` is defined as `String(50)` in this schema, SQL functions like
  `max`, `min`, `avg`, and `sum` need a numeric type. `cast(..., Numeric)`
  converts the string column to a decimal number inside the SQL query.

Why `result.one()`?
- An aggregate query without `GROUP BY` always returns exactly one summary row,
  whose columns can be accessed by index (`row[0]`, `row[1]`, ...).

Run with:
    uvicorn aggregation_query:app --reload
"""

from datetime import datetime
from fastapi import FastAPI
from sqlalchemy import (
    BigInteger,
    Column,
    DateTime,
    Numeric,
    String,
    cast,
    func,
    select,
)
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import declarative_base, sessionmaker

app = FastAPI(title="SQLAlchemy Aggregation Queries")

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
# 2. ORM Model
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


# ---------------------------------------------------------------------------
# 3. Product Statistics Endpoint
# ---------------------------------------------------------------------------
@app.get("/product-stats")
async def product_stats():
    """
    Computes count, max, min, average, and sum of product prices in one query.
    """
    async with DB_Session() as session:
        result = await session.execute(
            select(
                func.count(ProductDB.id),
                func.max(cast(ProductDB.price, Numeric)),
                func.min(cast(ProductDB.price, Numeric)),
                func.avg(cast(ProductDB.price, Numeric)),
                func.sum(cast(ProductDB.price, Numeric)),
            )
        )

        row = result.one()

        return {
            "count": row[0],
            "max": row[1],
            "min": row[2],
            "avg": row[3],
            "sum": row[4],
        }
