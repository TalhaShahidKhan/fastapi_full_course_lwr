"""
SQLAlchemy ORM Approach (High-Level / Object-Based) with FastAPI
================================================================

What is SQLAlchemy ORM?
-----------------------
ORM stands for Object-Relational Mapping.
Instead of writing SQL-like Table objects (Core), database tables are
represented as Python classes, rows as Python objects, and columns as class
attributes.

Key Advantages of ORM (covered in this file):
1. Clean Code (No Raw SQL) - Work with Python classes & objects.
2. Faster CRUD - Create, read, update, and delete records with minimal code.
3. Logic Inside Model - Add helper methods (e.g., `full_name()`) directly on models.
4. Auto Serialization - Convert ORM objects into JSON-friendly dictionaries.
5. Default Values - Automatically populate fields like `created_at` timestamps.
6. Reusability & Maintainability - Centralized model definitions.

Core vs ORM & Industry Best Practice:
-------------------------------------
- Use ORM (~80% of the time): CRUD APIs, fast development, readable/maintainable code.
- Use Raw SQL / Core (~20% of the time): Complex reporting queries, heavy joins +
  aggregations, and performance-critical paths.
- Hybrid approach = Best Practice!

Run this app with:
    uvicorn orm_approach:app --reload
"""

from datetime import datetime

import uvicorn
from fastapi import FastAPI

from sqlalchemy import Column, DateTime, Integer, String, select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import declarative_base, sessionmaker

app = FastAPI(title="SQLAlchemy ORM Example")

# ---------------------------------------------------------------------------
# 1. Database Connection (Async Engine)
# ---------------------------------------------------------------------------
# `echo=True` logs all generated SQL queries to the terminal — very useful
# while learning and debugging! (Disable in production.)
DATABASE_URL = "postgresql+asyncpg://rabbilhasan:@localhost:5432/sales_db"
engine = create_async_engine(DATABASE_URL, echo=True)

# ---------------------------------------------------------------------------
# 2. Async Session Factory
# ---------------------------------------------------------------------------
# Unlike Core (which uses raw connections), ORM uses a `Session` to track
# object state, manage transactions (add, commit, rollback), and query models.
# `expire_on_commit=False` prevents SQLAlchemy from expiring object attributes
# after `await session.commit()`, which is important in async FastAPI code.
AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

# ---------------------------------------------------------------------------
# 3. Declarative Base & ORM Model (Clean Code - No Raw SQL)
# ---------------------------------------------------------------------------
# All ORM models inherit from `Base`. SQLAlchemy uses this base class to map
# your Python classes to actual database tables.
Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    firstname = Column(String(50))
    lastname = Column(String)
    email = Column(String)
    mobile = Column(String)
    password = Column(String)
    otp = Column(String)

    # 8. Default Value:
    # Automatically sets `created_at` to the current UTC timestamp when a new
    # User is inserted if no value is explicitly provided.
    created_at = Column(DateTime, default=datetime.now())

    # 5. Logic Inside Model:
    # Because ORM models are normal Python classes, you can attach business
    # logic and helper methods directly to them.
    def full_name(self):
        return f"{self.firstname} {self.lastname}"


# ---------------------------------------------------------------------------
# 4. Health Check Endpoint (Using Context Manager)
# ---------------------------------------------------------------------------
@app.get("/db-check")
async def db_check():
    """
    Uses `async with engine.connect() as conn:` so the connection is
    automatically closed when the block exits (even if an error occurs).
    """
    try:
        async with engine.connect() as conn:
            return {"status": "success", "message": "DB Connected"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


# ---------------------------------------------------------------------------
# 5. Reading ORM Objects
# ---------------------------------------------------------------------------
@app.get("/hello")
async def say_hello():
    """
    Fetches all users as ORM `User` objects.
    `result.scalars().all()` extracts the model instances from the query result.
    """
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User))
        data = result.scalars().all()  # Returns list of User ORM objects
        return data


# ---------------------------------------------------------------------------
# 6. Faster CRUD (Create)
# ---------------------------------------------------------------------------
@app.post("/create_user")
async def create_user():
    """
    Creates a new `User` instance in Python, stages it with `session.add()`,
    and persists it to PostgreSQL with `await session.commit()`.
    No INSERT SQL statement needed!
    """
    async with AsyncSessionLocal() as session:
        user = User(
            firstname="Rabbil",
            lastname="Hasan",
            password="123",
            otp="123",
            mobile="123",
            email="r@mail.com",
        )
        session.add(user)
        await session.commit()
        return {"msg": "created"}


# ---------------------------------------------------------------------------
# 7. Using Model Methods & Primary Key Lookup
# ---------------------------------------------------------------------------
@app.get("/user_list")
async def user_list():
    """
    `session.get(User, 1)` fetches a single row by its primary key (id=1),
    then calls the custom `full_name()` method defined on the `User` model.
    """
    async with AsyncSessionLocal() as session:
        result = await session.get(User, 1)
        if not result:
            return {"error": "User with id=1 not found"}
        return result.full_name()


# ---------------------------------------------------------------------------
# 8. Auto Serialization
# ---------------------------------------------------------------------------
@app.get("/users-json")
async def users_json():
    """
    Converts ORM objects into plain dictionaries using `u.__dict__` for JSON
    serialization.
    Note: SQLAlchemy attaches an internal `_sa_instance_state` key to `__dict__`;
    in production, using a Pydantic response schema (`from_attributes=True`)
    is cleaner and avoids exposing internal state or sensitive fields like `password`.
    """
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User))
        users = result.scalars().all()
        return [u.__dict__ for u in users]


# ---------------------------------------------------------------------------
# 9. Testing Default Column Values
# ---------------------------------------------------------------------------
@app.post("/default")
async def default_test():
    """
    Inserts a User without passing `created_at`. SQLAlchemy automatically
    populates `created_at` using `default=datetime.utcnow`.
    """
    async with AsyncSessionLocal() as session:
        user = User(firstname="AutoTime")
        session.add(user)
        await session.commit()
        return {"msg": "timestamp auto added"}


if __name__ == "__main__":
    uvicorn.run("main:app", host="localhost", port=8000, reload=True)
