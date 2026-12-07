"""
SQLAlchemy Core Approach (Low-Level / SQL-Like) with FastAPI
============================================================

What is SQLAlchemy Core?
------------------------
SQLAlchemy is Python's most powerful database toolkit and works in two ways:
1. SQLAlchemy Core (Low-level / SQL-like) -> This file
2. SQLAlchemy ORM (High-level / Object-based) -> See orm_approach.py

In SQLAlchemy Core:
- You write queries that look and feel like raw SQL, but using Python syntax.
- It acts as a Query Builder + SQL abstraction layer.
- Benefits:
  * Database Independent (PostgreSQL, MySQL, SQLite, etc.)
  * Built-in SQL Injection protection (parameterized queries)
  * Full control over SQL execution
  * Slightly faster than ORM (less abstraction overhead)
  * Best suited for complex reporting queries, heavy joins, aggregations,
    and performance-critical operations.

Required Packages:
------------------
    pip install fastapi uvicorn sqlalchemy
    pip install psycopg2-binary   # Sync PostgreSQL driver
    pip install asyncpg           # Async PostgreSQL driver (used below)
    pip install greenlet          # Required for SQLAlchemy async context switching

Run this app with:
    uvicorn core_approach:app --reload
"""

from fastapi import FastAPI

from sqlalchemy import Column, Integer, MetaData, String, Table, select
from sqlalchemy.ext.asyncio import create_async_engine

app = FastAPI(title="SQLAlchemy Core Example")

# ---------------------------------------------------------------------------
# 1. Database Connection (Async Engine)
# ---------------------------------------------------------------------------
# create_async_engine creates a connection pool to PostgreSQL using `asyncpg`.
# Format: "dialect+driver://username:password@host:port/database_name"
DATABASE_URL = "postgresql+asyncpg://rabbilhasan:@localhost:5432/sales_db"
engine = create_async_engine(DATABASE_URL)

# ---------------------------------------------------------------------------
# 2. MetaData & Table Definition
# ---------------------------------------------------------------------------
# MetaData() is a container object that holds all your Table definitions,
# schemas, and database-level metadata in one place.
metadata = MetaData()

# In Core, tables are defined directly using Table() and Column() rather than
# Python classes (unlike ORM).
users = Table(
    "users",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("firstname", String(50)),
)


# ---------------------------------------------------------------------------
# 3. Health Check Endpoint (Testing DB Connectivity)
# ---------------------------------------------------------------------------
@app.get("/db-check")
async def db_check():
    """
    Tests whether FastAPI can successfully open and close an async
    connection to the PostgreSQL database.
    """
    try:
        # Acquire a connection from the async engine pool
        conn = await engine.connect()
        # Always close the connection when done (or use `async with engine.connect() as conn:`)
        await conn.close()
        return {"status": "success", "message": "DB Connected"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


# ---------------------------------------------------------------------------
# 4. Querying Data with SQLAlchemy Core
# ---------------------------------------------------------------------------
@app.get("/hello")
async def say_hello():
    """
    Executes a SELECT query on the `users` table using SQLAlchemy Core's
    query builder (`select(users)`).
    """
    conn = await engine.connect()

    # select(users) builds: SELECT users.id, users.firstname FROM users
    result = await conn.execute(select(users))

    # Core returns low-level Row objects by default.
    # .mappings().all() converts each row into a dict-like RowMapping
    # so FastAPI can automatically serialize the result into JSON.
    data = result.mappings().all()

    await conn.close()
    return data


if __name__ == "__main__":
    uvicorn.run("main:app", host="localhost", port=8000, reload=True)
