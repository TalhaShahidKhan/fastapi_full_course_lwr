"""
3. SQLAlchemy Insert Query (add, commit, refresh & bulk insert)
=================================================================

How `add()`, `commit()`, and `refresh()` work in SQLAlchemy:
-------------------------------------------------------------
1. `session.add(user)`:
   - Registers the Python object in the session's memory ("pending state").
   - Nothing is sent to the database yet; no SQL query has run.
   - No row exists in the DB yet.

2. `await session.commit()`:
   - Triggers the actual database operation: SQLAlchemy flushes
     (`INSERT INTO users ...`) and commits the transaction.
   - Data is now saved in the DB and the transaction is finalized.

3. `await session.refresh(user)`:
   - Reloads the object from the DB so auto-generated fields are populated
     on the Python instance:
     * `id` (auto-increment primary key)
     * `created_at` (server/DB default timestamps)
     * Other default column values
   - Prevents bugs where `user.id` is `None` or missing `created_at` after commit.

4. `session.add_all(users)`:
   - Stages a list of ORM objects in memory at once for bulk insertion,
     followed by a single `await session.commit()`.

Run with:
    uvicorn insert_query:app --reload
"""

from typing import List
from fastapi import FastAPI
from pydantic import BaseModel
from sqlalchemy import Column, Integer, String
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import declarative_base, sessionmaker

app = FastAPI(title="SQLAlchemy Insert Queries")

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
# 2. Pydantic Validation Schema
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
# 4. Single Insert (add -> commit -> refresh)
# ---------------------------------------------------------------------------
@app.post("/create_user")
async def create_user(data: UserCreate):
    """
    Inserts a single user into the database and refreshes the instance
    so the auto-generated `user.id` is available to return.
    """
    try:
        async with DB_Session() as session:
            user = UserDB(**data.model_dump())

            session.add(user)            # Step 1: Pending state in memory
            await session.commit()       # Step 2: INSERT & finalize transaction
            await session.refresh(user)  # Step 3: Reload DB-generated fields (e.g. id)

            return {"id": user.id}
    except Exception as e:
        return {"error": str(e)}


# ---------------------------------------------------------------------------
# 5. Bulk Insert (add_all -> commit)
# ---------------------------------------------------------------------------
@app.post("/create_users_bulk")
async def create_users_bulk(data: List[UserCreate]):
    """
    Accepts a JSON array of users, converts each item to a `UserDB` object,
    and inserts them all in a single transaction using `session.add_all()`.
    """
    try:
        async with DB_Session() as session:
            users = [UserDB(**user.model_dump()) for user in data]
            session.add_all(users)
            await session.commit()
            return {"msg": "users created"}
    except Exception as e:
        return {"error": str(e)}
