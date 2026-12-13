"""
7. Enum Validation (Strict Control) & 8. Optional Validation in Pydantic
=======================================================================

Part A: Enum Validation (`str, Enum`)
-------------------------------------
When a field should only accept a fixed set of values (like `"kg"` or `"pcs"`),
subclass `(str, Enum)`. FastAPI even turns Enums into dropdowns in `/docs`!
- Inheriting from `str` makes JSON serialization seamless and lets Pydantic
  compare enum values cleanly against strings.

Part B: Optional Validation (`Optional[T] = None`)
--------------------------------------------------
- `description: Optional[str] = None` means:
  1. The field may be omitted in the JSON request (defaults to `None`).
  2. The field may explicitly be passed as `null` (`None`).
  3. If a non-null value IS passed, it must still be a `str` (and pass any
     `Field(...)` constraints attached to it).
- Important: Writing `description: Optional[str]` WITHOUT `= None` allows `None`
  as a value, but the key is still REQUIRED in the JSON payload! Always add
  `= None` (or `Field(default=None, ...)`) when you want a field to be optional.
- Note: In Python 3.10+, `str | None = None` is equivalent to `Optional[str] = None`.

Run this app:
-------------
    uvicorn 07_enum_and_optional_validation:app --reload
Then open: http://127.0.0.1:8000/docs
"""

from decimal import Decimal
from enum import Enum
from typing import Optional

import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="07 - Enum & Optional Validation")


# --- Section 7: Enum Validation ---
class UnitEnum(str, Enum):
    KG = "kg"
    PCS = "pcs"


class ProductCreate(BaseModel):
    name: str
    price: Decimal = Field(gt=0, multiple_of=Decimal("0.01"))
    unit: UnitEnum


# --- Section 8: Optional Validation ---
class Product(BaseModel):
    name: str
    description: Optional[str] = None
    # Optional field WITH extra validation when a string IS provided:
    short_note: Optional[str] = Field(default=None, min_length=5, max_length=120)


@app.post("/products/enum")
async def create_product_with_enum(product: ProductCreate):
    """
    Test payload (valid):
        {"name": "Basmati Rice", "price": "120.50", "unit": "kg"}

    Test payload (invalid -> 422 error):
        {"name": "Basmati Rice", "price": "120.505", "unit": "liter"}
        # `price` fails multiple_of=0.01 and `unit` is not in ("kg", "pcs")
    """
    return {
        "message": "Valid enum product",
        "name": product.name,
        "price": str(product.price),
        "unit": product.unit.value,
    }


@app.post("/products/optional")
async def create_product_with_optional(product: Product):
    """
    Test payload 1 (description omitted):
        {"name": "Notebook"}

    Test payload 2 (description provided):
        {"name": "Notebook", "description": "A5 ruled notebook", "short_note": "In stock"}

    Test payload 3 (invalid short_note -> 422 error):
        {"name": "Notebook", "short_note": "hi"}  # < 5 chars when provided
    """
    return {"message": "Valid optional fields", "product": product}


if __name__ == "__main__":
    uvicorn.run(
        "07_enum_and_optional_validation:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )
