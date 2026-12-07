"""
12. SQLAlchemy Limit & Offset (Pagination)
==========================================

Why use `.offset()` and `.limit()`?
-----------------------------------
Returning thousands of database rows in a single API call is slow and consumes
too much memory. Pagination solves this by fetching one "page" at a time:
- `.offset(skip)`: Skips the first `skip` rows.
- `.limit(take)`: Returns at most `take` rows after the offset.

Example requests:
- `GET /products`                -> First 10 rows (`skip=0, take=10`)
- `GET /products?skip=10&take=10` -> Next 10 rows (page 2)

Run with:
    uvicorn limit_offset:app --reload
"""

from datetime import datetime
from fastapi import FastAPI
from sqlalchemy import BigInteger, Column, DateTime, String, select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import declarative_base, sessionmaker

app = FastAPI(title="SQLAlchemy Limit & Offset Pagination")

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
# 3. Paginated Products Endpoint
# ---------------------------------------------------------------------------
@app.get("/products")
async def get_products(skip: int = 0, take: int = 10):
    """
    Fetches a paginated list of products using `.offset(skip)` and `.limit(take)`.
    """
    async with DB_Session() as session:
        result = await session.execute(
            select(ProductDB)
            .offset(skip)  # How many rows to skip
            .limit(take)   # Maximum number of rows to return
        )

        products = result.scalars().all()
        return products
