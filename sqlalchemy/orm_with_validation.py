"""
SQLAlchemy ORM + Pydantic Validation & Type Safety with FastAPI
=================================================================

Why Combine SQLAlchemy ORM with Pydantic?
-----------------------------------------
In FastAPI, SQLAlchemy and Pydantic solve two different problems:
1. SQLAlchemy ORM (`ORMModel` / `User`):
   - Defines how data is stored in the database table (`users`).
2. Pydantic (`BaseModel` / `UserCreate`):
   - Defines how incoming API request data is validated and typed.

Benefits of Using Pydantic Validation with ORM:
- Automatic Request Validation: Invalid types or missing required fields are
  rejected automatically with a clear 422 Unprocessable Entity response before
  your database code even runs.
- Type Safety: Guarantees fields like `email` (`EmailStr`) or `firstname` (`str`)
  match expected types and formats.
- Clean Unpacking: `User(**data.model_dump())` converts the validated Pydantic
  model into a dictionary and unpacks it directly into the SQLAlchemy `User` model.

Note on `EmailStr`:
-------------------
`EmailStr` validates email format (e.g., `user@example.com`). It requires the
`email-validator` package:
    pip install email-validator
    # or: pip install "pydantic[email]"

Run this app with:
    uvicorn orm_with_validation:app --reload
"""

import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel, EmailStr

from sqlalchemy import Column, Integer, String
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import declarative_base, sessionmaker

app = FastAPI(title="SQLAlchemy ORM with Pydantic Validation")

# ---------------------------------------------------------------------------
# 1. Database Engine & Async Session Setup
# ---------------------------------------------------------------------------
DATABASE_URL = "postgresql+asyncpg://rabbilhasan:@localhost:5432/sales_db"
engine = create_async_engine(DATABASE_URL, echo=True)

DB_Session = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

# ---------------------------------------------------------------------------
# 2. SQLAlchemy ORM Model (Database Layer)
# ---------------------------------------------------------------------------
ORMModel = declarative_base()


class User(ORMModel):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    firstname = Column(String)
    lastname = Column(String)
    email = Column(String)
    mobile = Column(String)
    password = Column(String)
    otp = Column(String)


# ---------------------------------------------------------------------------
# 3. Pydantic Schema (Validation & Type Safety Layer)
# ---------------------------------------------------------------------------
class UserCreate(BaseModel):
    firstname: str
    lastname: str
    email: EmailStr  # Validates that the input is a valid email address
    mobile: str
    password: str
    otp: str


# ---------------------------------------------------------------------------
# 4. Create User Endpoint with Validation
# ---------------------------------------------------------------------------
@app.post("/create_user")
async def create_user(data: UserCreate):
    """
    FastAPI automatically parses the JSON request body into `UserCreate`.
    - If validation fails (e.g. invalid email or missing field), FastAPI
      returns a 422 error without touching the database.
    - If validation succeeds, `data.model_dump()` converts the Pydantic model
      to a dict and `User(**...)` maps it to the SQLAlchemy ORM model.
    """
    try:
        async with DB_Session() as session:
            user = User(**data.model_dump())
            session.add(user)
            await session.commit()
            return {"msg": "created"}
    except Exception as e:
        return {"error": str(e)}


# ---------------------------------------------------------------------------
# 5. Type Safety Demonstration Endpoint
# ---------------------------------------------------------------------------
@app.post("/type-check")
async def type_check(data: UserCreate):
    """
    Demonstrates Pydantic type safety: if this handler executes, `data` is
    guaranteed to have valid strings and a valid `EmailStr`.
    """
    return {
        "status": "valid",
        "validated_data": data.model_dump(),
    }


if __name__ == "__main__":
    uvicorn.run("main:app", host="localhost", port=8000, reload=True)
