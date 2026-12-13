"""
3. Decimal Validation in Pydantic (Important for Money)
=======================================================

Why use `Decimal` instead of `float` for money?
-----------------------------------------------
Floating-point numbers (`float`) are stored in binary and suffer from rounding
inaccuracies (for example, in Python: `0.1 + 0.2 == 0.30000000000000004`).
For prices, taxes, and financial balances, `decimal.Decimal` stores exact
base-10 numbers so cents/paisa never drift.

Field Constraints Covered:
--------------------------
- `max_digits`     -> Maximum total number of digits allowed (before + after decimal)
                      Example: `12345678.90` has 10 digits total.
- `decimal_places` -> Maximum number of digits allowed after the decimal point.
                      Example: `19.99` has 2 decimal places; `19.999` is rejected.

Tip:
----
You can combine `Decimal` constraints with numeric bounds like `gt=0` so prices
cannot be negative or zero.

Run this app:
-------------
    uvicorn 03_decimal_validation:app --reload
Then open: http://127.0.0.1:8000/docs
"""

from decimal import Decimal

import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="03 - Decimal Validation")


class ProductPrice(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    price: Decimal = Field(
        gt=0,
        max_digits=10,
        decimal_places=2,
        description="Exact monetary price: max 10 total digits, max 2 decimal places",
    )


@app.post("/products/decimal-check")
async def create_product_decimal(product: ProductPrice):
    """
    In JSON, you can send `"199.99"` (as string, recommended for exactness)
    or `199.99` (as number); Pydantic parses both into Python `Decimal`.

    Test payload (valid):
        {"name": "USB-C Hub", "price": "1499.50"}

    Test payload (invalid -> 422 error):
        {"name": "USB-C Hub", "price": "19.999"}       # more than 2 decimal places
        {"name": "USB-C Hub", "price": "123456789.12"} # 11 digits (> max_digits=10)
        {"name": "USB-C Hub", "price": "-10.00"}       # fails gt=0
    """
    return {
        "message": "Valid Decimal price",
        "name": product.name,
        "price": str(product.price),
        "python_type": type(product.price).__name__,
    }


if __name__ == "__main__":
    uvicorn.run("03_decimal_validation:app", host="0.0.0.0", port=8000, reload=True)
