"""
11. Mixing Raw SQL with SQLAlchemy
==================================

When to use Raw SQL inside SQLAlchemy:
--------------------------------------
Remember the Hybrid Best Practice:
- ~80% ORM (standard CRUD, readable/maintainable endpoints)
- ~20% Raw SQL / Core (complex reporting queries, heavy joins/aggregations,
  or performance-critical SQL)

How `text()` works:
- `sqlalchemy.text("...")` lets you execute raw SQL safely inside your
  existing async `DB_Session`.
- `result.mappings().all()` converts raw result rows into dict-like mappings
  so FastAPI can serialize them to JSON.
- Tip: If passing user input into raw SQL, ALWAYS use bound parameters like
  `text("SELECT * FROM products WHERE id = :id"), {"id": product_id}` to
  prevent SQL injection!

Run with:
    uvicorn raw_sql_mix:app --reload
"""

from fastapi import FastAPI
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import declarative_base, sessionmaker

app = FastAPI(title="SQLAlchemy + Raw SQL Mix")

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

DBModel = declarative_base()


# ---------------------------------------------------------------------------
# 2. Raw SQL Query Endpoint
# ---------------------------------------------------------------------------
@app.get("/raw-products")
async def raw_products():
    """
    Executes a raw SQL query using `text()` inside an async ORM session and
    returns dict-like rows via `.mappings().all()`.
    """
    async with DB_Session() as session:
        result = await session.execute(
            text("SELECT * FROM products")
        )
        rows = result.mappings().all()  # Convert rows to dict-like mappings
        return rows
