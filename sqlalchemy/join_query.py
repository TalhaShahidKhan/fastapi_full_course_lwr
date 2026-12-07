"""
6, 7, 8 & 9. SQLAlchemy Join Queries (Inner, Left, Right/Reversed & Triple Join)
================================================================================

Covers all join patterns from the course:
1. Pure Inner Join (`.join(...)`)
   - Returns ONLY rows that have matching records in both tables.
2. Inner Join Reversed
   - Starts from Category -> Product using `.join(CategoryDB.products)`.
3. Left Join (`.outerjoin(...)`)
   - Returns ALL rows from the left table (`ProductDB`), even if `category` is None.
4. Left Join Reversed / Right Join Pattern
   - SQLAlchemy doesn't have a separate `.rightjoin()` method; instead, you
     swap the table order and use `.outerjoin(CategoryDB.products)` to get all
     categories even when a category has no products (`p` is `None`).
5. Multiple Table (Triple) Join
   - Chains multiple `.outerjoin()` calls to combine `ProductDB`, `CategoryDB`,
     and `UserDB` in one query.

Note on `result.all()` vs `result.scalars().all()`:
- When selecting multiple models like `select(ProductDB, CategoryDB)`, each row
  is a tuple `(product, category)`, so we use `result.all()` (NOT `scalars()`).

Run with:
    uvicorn join_query:app --reload
"""

from datetime import datetime
from fastapi import FastAPI
from sqlalchemy import BigInteger, Column, DateTime, ForeignKey, String, select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

app = FastAPI(title="SQLAlchemy Join Queries")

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
# 2. ORM Models with Foreign Keys & Relationships
# ---------------------------------------------------------------------------
DBModel = declarative_base()


class UserDB(DBModel):
    __tablename__ = "users"

    id = Column(BigInteger, primary_key=True, index=True)
    firstname = Column(String(50))
    lastname = Column(String(50))
    email = Column(String(50))
    mobile = Column(String(50))

    categories = relationship("CategoryDB", back_populates="user")
    products = relationship("ProductDB", back_populates="user")


class CategoryDB(DBModel):
    __tablename__ = "categories"

    id = Column(BigInteger, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    user_id = Column(BigInteger, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    user = relationship("UserDB", back_populates="categories")
    products = relationship("ProductDB", back_populates="category")


class ProductDB(DBModel):
    __tablename__ = "products"

    id = Column(BigInteger, primary_key=True, index=True)
    user_id = Column(BigInteger, ForeignKey("users.id"))
    category_id = Column(BigInteger, ForeignKey("categories.id"))
    name = Column(String(100))
    price = Column(String(50))
    unit = Column(String(50))
    img_url = Column(String(100))
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    user = relationship("UserDB", back_populates="products")
    category = relationship("CategoryDB", back_populates="products")


# ---------------------------------------------------------------------------
# 6. Pure Inner Join (Product -> Category & Category -> Product)
# ---------------------------------------------------------------------------
@app.get("/inner-join")
async def inner_join():
    """
    INNER JOIN: Returns only products that belong to an existing category.
    """
    async with DB_Session() as session:
        result = await session.execute(
            select(ProductDB, CategoryDB).join(ProductDB.category)
        )
        rows = result.all()
        return [
            {
                "product_name": p.name,
                "category_name": c.name,
            }
            for p, c in rows
        ]


@app.get("/inner-join-reverse")
async def inner_join_reverse():
    """
    INNER JOIN (Reversed): Starts from CategoryDB and joins ProductDB.
    Only categories that have at least one product are returned.
    """
    async with DB_Session() as session:
        result = await session.execute(
            select(CategoryDB, ProductDB).join(CategoryDB.products)
        )
        rows = result.all()
        return [
            {
                "product_name": p.name,
                "category_name": c.name,
            }
            for c, p in rows
        ]


# ---------------------------------------------------------------------------
# 7 & 8. Left Join & Reversed (Right Join Equivalent)
# ---------------------------------------------------------------------------
@app.get("/left-join")
async def left_join():
    """
    LEFT JOIN: Returns ALL products, even if `category` is None.
    """
    async with DB_Session() as session:
        result = await session.execute(
            select(ProductDB, CategoryDB).outerjoin(ProductDB.category)
        )
        rows = result.all()
        return [
            {
                "name": p.name,
                "price": p.price,
                "category": {"name": c.name} if c else None,
            }
            for p, c in rows
        ]


@app.get("/left-join-reversed")
async def left_join_reversed():
    """
    LEFT JOIN REVERSED (Right Join pattern):
    Returns ALL categories, even if a category has no products (`p` is None).
    """
    async with DB_Session() as session:
        result = await session.execute(
            select(CategoryDB, ProductDB).outerjoin(CategoryDB.products)
        )
        rows = result.all()
        return [
            {
                "category": {
                    "id": c.id,
                    "name": c.name,
                },
                # If no product exists for this category, return None
                "product": {
                    "id": p.id,
                    "name": p.name,
                    "price": p.price,
                }
                if p
                else None,
            }
            for c, p in rows
        ]


# ---------------------------------------------------------------------------
# 9. Multiple Table Join (Triple Join: Product + Category + User)
# ---------------------------------------------------------------------------
@app.get("/triple-join")
async def triple_join():
    """
    Joins three tables (`products`, `categories`, `users`) in a single query
    using chained `.outerjoin()` calls.
    """
    async with DB_Session() as session:
        result = await session.execute(
            select(ProductDB, CategoryDB, UserDB)
            .outerjoin(ProductDB.category)  # Product -> Category
            .outerjoin(ProductDB.user)      # Product -> User
        )
        rows = result.all()

        return [
            {
                "product": {
                    "name": p.name,
                    "price": p.price,
                },
                "category": {"name": c.name} if c else None,
                "user": {
                    "name": f"{u.firstname} {u.lastname}",
                    "email": u.email,
                }
                if u
                else None,
            }
            for p, c, u in rows
        ]
