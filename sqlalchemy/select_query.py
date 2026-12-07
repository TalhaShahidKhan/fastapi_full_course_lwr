"""
4. SQLAlchemy Select Query (Single Row & Multiple Rows)
=======================================================

How `select()`, `scalars()`, `.first()`, and `.all()` work:
------------------------------------------------------------
- `select(UserDB)`: Builds a SELECT query for the `users` table.
- `.where(UserDB.id == user_id)`: Adds a SQL WHERE clause to filter rows.
- `result.scalars()`: Extracts the ORM `UserDB` model objects from the raw
  SQLAlchemy result rows.
- `.first()`: Returns the first matching `UserDB` object (or `None` if no match).
- `.all()`: Returns a Python `list` of all matching `UserDB` objects.

Run with:
    uvicorn select_query:app --reload
"""

from fastapi import FastAPI
from pydantic import BaseModel
from sqlalchemy import Column, Integer, String, select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import declarative_base, sessionmaker

app = FastAPI(title="SQLAlchemy Select Queries")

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
# 2. Pydantic Schema (for reference / request validation)
# ---------------------------------------------------------------------------
class UserCreate(BaseModel):
    firstname: str
    lastname: str
    email: str
    mobile: str
    password: str
    otp: str


# ---------------------------------------------------------------------------
# 3. SQLAlchemy ORM Model
# ---------------------------------------------------------------------------
DBModel = declarative_base()


class UserDB(DBModel):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    firstname = Column(String, default="Default Value")
    lastname = Column(String)
    email = Column(String)
    mobile = Column(String)
    password = Column(String)
    otp = Column(String)


# ---------------------------------------------------------------------------
# 4. Query Single Row API
# ---------------------------------------------------------------------------
@app.get("/users/{user_id}")
async def get_user(user_id: int):
    """
    Fetches a single user matching `user_id` using `.where()` and `.first()`.
    Returns `None` (JSON `null`) if no user with that ID exists.
    """
    async with DB_Session() as session:
        result = await session.execute(
            select(UserDB).where(UserDB.id == user_id)
        )
        user = result.scalars().first()
        return user


# ---------------------------------------------------------------------------
# 5. Query Multiple Rows API
# ---------------------------------------------------------------------------
@app.get("/users")
async def get_user_all():
    """
    Fetches all rows from the `users` table using `result.scalars().all()`.
    """
    async with DB_Session() as session:
        result = await session.execute(select(UserDB))
        users = result.scalars().all()
        return users
