"""
5. SQLAlchemy Filter Query (WHERE Conditions)
=============================================

Covers all 8 common WHERE filtering techniques in SQLAlchemy:
1. Basic Comparison     : ==, !=, >, <, >=, <=
2. Pattern Matching     : .like() (case-sensitive), .ilike() (case-insensitive)
3. Set / Multiple Values: .in_([...]), .not_in([...])
4. Logical Conditions   : and_(), or_(), not_()
5. Range Query          : .between(low, high)
6. NULL Handling        : .is_(None), .is_not(None)
7. String Operations    : .startswith(), .endswith(), .contains()
8. Date Filtering       : Comparing DateTime columns with Python `datetime`

Note:
- Since `ProductDB.price` is stored as `String(50)` in this example schema,
  `cast(ProductDB.price, Float)` converts it to a numeric type in SQL so
  numeric comparisons (`>`, `<`, `between`, etc.) work accurately.

Run with:
    uvicorn filter_query:app --reload
"""

from datetime import datetime
from fastapi import FastAPI
from sqlalchemy import (
    BigInteger,
    Column,
    DateTime,
    Float,
    ForeignKey,
    String,
    and_,
    cast,
    not_,
    or_,
    select,
)
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import declarative_base, sessionmaker

app = FastAPI(title="SQLAlchemy Filter Queries")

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
# 2. Database Table Model
# ---------------------------------------------------------------------------
DBModel = declarative_base()


class ProductDB(DBModel):
    __tablename__ = "products"

    id = Column(BigInteger, primary_key=True, index=True)
    user_id = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    category_id = Column(BigInteger, ForeignKey("categories.id"), nullable=True)
    name = Column(String(100), nullable=False)
    price = Column(String(50), nullable=False)
    unit = Column(String(50), nullable=True)
    img_url = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


# ---------------------------------------------------------------------------
# 1. Basic Comparison (==, !=, >, <, >=, <=)
# ---------------------------------------------------------------------------
@app.get("/basic_comparison/{price}")
async def basic_comparison(price: int):
    """
    Demonstrates basic comparison operators on a column.
    Uncomment any of the alternatives below to test ==, >=, <=, >, <, !=.
    """
    async with DB_Session() as session:
        query = select(ProductDB).where(cast(ProductDB.price, Float) == price)
        # query = select(ProductDB).where(cast(ProductDB.price, Float) >= price)
        # query = select(ProductDB).where(cast(ProductDB.price, Float) <= price)
        # query = select(ProductDB).where(cast(ProductDB.price, Float) > price)
        # query = select(ProductDB).where(cast(ProductDB.price, Float) < price)
        # query = select(ProductDB).where(cast(ProductDB.price, Float) != price)
        result = await session.execute(query)
        return result.scalars().all()


# ---------------------------------------------------------------------------
# 2. Pattern Matching (Search with LIKE / ILIKE)
# ---------------------------------------------------------------------------
@app.get("/pattern_matching/{keyword}")
async def pattern_matching(keyword: str):
    """
    - `.like("%keyword%")`: Case-sensitive pattern search.
    - `.ilike("%keyword%")`: Case-insensitive pattern search (PostgreSQL).
    """
    async with DB_Session() as session:
        # query = select(ProductDB).where(ProductDB.name.like(f"%{keyword}%"))
        query = select(ProductDB).where(ProductDB.name.ilike(f"%{keyword}%"))
        result = await session.execute(query)
        return result.scalars().all()


# ---------------------------------------------------------------------------
# 3. Set / Multiple Values (IN / NOT IN)
# ---------------------------------------------------------------------------
@app.get("/in_not_in")
async def in_not_in():
    """
    Matches rows whose ID is inside (`.in_()`) or outside (`.not_in()`) a list.
    """
    async with DB_Session() as session:
        # query = select(ProductDB).where(ProductDB.id.not_in([1, 2, 3]))
        query = select(ProductDB).where(ProductDB.id.in_([1, 2, 3]))
        result = await session.execute(query)
        return result.scalars().all()


# ---------------------------------------------------------------------------
# 4. Logical Conditions (and_, or_, not_)
# ---------------------------------------------------------------------------
@app.get("/logical_condition/and")
async def logical_condition_and():
    """`and_()`: Both conditions must be true (100 < price < 500)."""
    async with DB_Session() as session:
        query = select(ProductDB).where(
            and_(
                cast(ProductDB.price, Float) > 100,
                cast(ProductDB.price, Float) < 500,
            )
        )
        result = await session.execute(query)
        return result.scalars().all()


@app.get("/logical_condition/or")
async def logical_condition_or():
    """`or_()`: At least one condition must be true."""
    async with DB_Session() as session:
        query = select(ProductDB).where(
            or_(
                cast(ProductDB.price, Float) > 100,
                cast(ProductDB.price, Float) < 500,
            )
        )
        result = await session.execute(query)
        return result.scalars().all()


@app.get("/logical_condition/not")
async def logical_condition_not():
    """`not_()`: Negates the wrapped condition (NOT between 100 and 500)."""
    async with DB_Session() as session:
        query = select(ProductDB).where(
            not_(
                and_(
                    cast(ProductDB.price, Float) > 100,
                    cast(ProductDB.price, Float) < 500,
                )
            )
        )
        result = await session.execute(query)
        return result.scalars().all()


# ---------------------------------------------------------------------------
# 5. Range Query (BETWEEN)
# ---------------------------------------------------------------------------
@app.get("/range_query")
async def range_query():
    """`.between(100.00, 500.00)` is inclusive of both endpoints."""
    async with DB_Session() as session:
        query = select(ProductDB).where(
            cast(ProductDB.price, Float).between(100.00, 500.00)
        )
        result = await session.execute(query)
        return result.scalars().all()


# ---------------------------------------------------------------------------
# 6. NULL Handling (is_ / is_not)
# ---------------------------------------------------------------------------
@app.get("/null_handler/not_null")
async def null_handler_not_null():
    """Always use `.is_not(None)` instead of `!= None` in SQLAlchemy."""
    async with DB_Session() as session:
        query = select(ProductDB).where(
            cast(ProductDB.price, Float).is_not(None)
        )
        result = await session.execute(query)
        return result.scalars().all()


@app.get("/null_handler/is_null")
async def null_handler_is_null():
    """Always use `.is_(None)` instead of `== None` in SQLAlchemy."""
    async with DB_Session() as session:
        query = select(ProductDB).where(
            cast(ProductDB.price, Float).is_(None)
        )
        result = await session.execute(query)
        return result.scalars().all()


# ---------------------------------------------------------------------------
# 7. String Operations (startswith, endswith, contains)
# ---------------------------------------------------------------------------
@app.get("/string_operations/{keyword}")
async def string_operations(keyword: str):
    """
    Helper methods for prefix, suffix, and substring matching:
    - `.startswith(keyword)` -> LIKE 'keyword%'
    - `.endswith(keyword)`   -> LIKE '%keyword'
    - `.contains(keyword)`   -> LIKE '%keyword%'
    """
    async with DB_Session() as session:
        # query = select(ProductDB).where(ProductDB.name.startswith(f"{keyword}"))
        # query = select(ProductDB).where(ProductDB.name.endswith(f"{keyword}"))
        query = select(ProductDB).where(ProductDB.name.contains(f"{keyword}"))
        result = await session.execute(query)
        return result.scalars().all()


# ---------------------------------------------------------------------------
# 8. Date Filtering
# ---------------------------------------------------------------------------
@app.get("/date_filtering/{date_to}")
async def date_filtering(date_to: str):
    """
    Parses a `YYYY-MM-DD` string (e.g. `2024-01-01`) into a Python `datetime`
    object and returns products created after that date.
    """
    async with DB_Session() as session:
        date_obj = datetime.strptime(date_to, "%Y-%m-%d")
        query = select(ProductDB).where(ProductDB.created_at > date_obj)
        result = await session.execute(query)
        return result.scalars().all()
