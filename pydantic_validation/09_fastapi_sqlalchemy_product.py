"""
9. FastAPI + Async SQLAlchemy + Pydantic Validation (PDF Page 1 Full Example)
=============================================================================

This file connects everything together in a real FastAPI + PostgreSQL (Async
SQLAlchemy) endpoint based on Page 1 of `Pydentic Validation.pdf`.

How the Layers Work Together:
-----------------------------
1. `ProductTable(DBModel)` -> SQLAlchemy ORM model representing the `products`
   database table.
2. `ProductCreate(BaseModel)` -> Pydantic schema validating the incoming JSON
   request body BEFORE the database session is even opened.
3. `ProductTable(**data.model_dump())` -> Unpacks the validated Pydantic fields
   into the SQLAlchemy ORM object cleanly.

Prerequisites to Run Against PostgreSQL:
----------------------------------------
1. Install database dependencies (not in the starter requirements.txt):
       pip install sqlalchemy asyncpg
2. Ensure PostgreSQL is running locally with database `sales_db` and table
   `products` (matching `DATABASE_URL` below).

Two Schemas Provided for Learning:
----------------------------------
- `/create_product` (exact Page 1 schema: basic types only)
- `/create_product_strict` (improved schema applying `Field()` & `@field_validator`
  concepts from Pages 1-5 of the PDF!)

Run this app:
-------------
    uvicorn 09_fastapi_sqlalchemy_product:app --reload
Then open: http://127.0.0.1:8000/docs
"""

from decimal import Decimal
from enum import Enum
from typing import Optional

import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, HttpUrl, field_validator
from sqlalchemy import BigInteger, Column, String
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# ---------------------------------------------------------------------------
# 1. Database Configuration (Async SQLAlchemy)
# ---------------------------------------------------------------------------
DATABASE_URL = "postgresql+asyncpg://rabbilhasan:@localhost:5432/sales_db"
engine = create_async_engine(DATABASE_URL)
DB_Session = sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
DBModel = declarative_base()


# ---------------------------------------------------------------------------
# 2. SQLAlchemy ORM Table Model
# ---------------------------------------------------------------------------
class ProductTable(DBModel):
    __tablename__ = "products"

    id = Column(BigInteger, primary_key=True, index=True)
    user_id = Column(BigInteger, nullable=False)
    category_id = Column(BigInteger, nullable=False)
    name = Column(String, nullable=False)
    price = Column(String, nullable=False)
    unit = Column(String, nullable=False)
    img_url = Column(String, nullable=True)


# ---------------------------------------------------------------------------
# 3. Pydantic Schemas (PDF Page 1 Basic vs. Validated Version)
# ---------------------------------------------------------------------------
class ProductCreate(BaseModel):
    """Basic schema from Page 1 of the PDF (type checking only)."""

    user_id: int
    category_id: int
    name: str
    price: str
    unit: str
    img_url: Optional[str] = None


class UnitEnum(str, Enum):
    KG = "kg"
    PCS = "pcs"
    LITER = "liter"


class ProductCreateStrict(BaseModel):
    """
    Upgraded schema combining the PDF's validation techniques:
    - Numeric bounds (`ge=100` on IDs)
    - String length (`min_length`, `max_length`)
    - Decimal money validation (`gt=0`, `max_digits=10`, `decimal_places=2`)
    - Enum control (`UnitEnum`)
    - Optional `HttpUrl` for `img_url`
    """

    user_id: int = Field(ge=100, description="User ID must be >= 100")
    category_id: int = Field(ge=100, description="Category ID must be >= 100")
    name: str = Field(min_length=3, max_length=100)
    price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    unit: UnitEnum
    img_url: Optional[HttpUrl] = None

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 3:
            raise ValueError("Name must have at least 3 non-space characters")
        return cleaned


# ---------------------------------------------------------------------------
# 4. FastAPI App & Endpoints
# ---------------------------------------------------------------------------
app = FastAPI(title="09 - FastAPI + SQLAlchemy + Pydantic Validation")


@app.post("/create_product")
async def create_product(data: ProductCreate):
    """Exact endpoint from Page 1 of the PDF."""
    try:
        async with DB_Session() as session:
            product = ProductTable(**data.model_dump())
            session.add(product)
            await session.commit()
            await session.refresh(product)
            return {
                "message": "Product created successfully",
                "id": product.id,
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/create_product_strict")
async def create_product_strict(data: ProductCreateStrict):
    """
    Same database insert, protected by strict Pydantic validation.
    Because `ProductTable.price`, `unit`, and `img_url` are `String` columns,
    we convert `Decimal`, `UnitEnum`, and `HttpUrl` to `str` before saving.
    """
    try:
        async with DB_Session() as session:
            product = ProductTable(
                user_id=data.user_id,
                category_id=data.category_id,
                name=data.name,
                price=str(data.price),
                unit=data.unit.value,
                img_url=str(data.img_url) if data.img_url else None,
            )
            session.add(product)
            await session.commit()
            await session.refresh(product)
            return {
                "message": "Strict product created successfully",
                "id": product.id,
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(
        "09_fastapi_sqlalchemy_product:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )
