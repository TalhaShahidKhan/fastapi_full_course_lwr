"""
1. Numeric Validation in Pydantic (`int`, `float`)
==================================================

In FastAPI, Pydantic validates incoming numeric values automatically before
your endpoint function runs. Using `Field()`, you can enforce numeric bounds
and constraints.

Field Constraints Covered:
--------------------------
- `gt`            -> Greater than (`>`)
- `ge`            -> Greater than or equal to (`>=`)
- `lt`            -> Less than (`<`)
- `le`            -> Less than or equal to (`<=`)
- `multiple_of`   -> Value must be an exact multiple of this number
- `allow_inf_nan` -> Allow or reject `inf`, `-inf`, and `NaN` (default is True;
                     set `allow_inf_nan=False` to reject them in APIs)

Note from the PDF example:
--------------------------
`price: float = Field(gt=0, ge=1, lt=1000, le=999)`
If both `gt=0` and `ge=1` are set, the stricter constraint (`ge=1`) wins.
Similarly, between `lt=1000` and `le=999`, `le=999` is stricter.
In real projects, you usually pick ONE lower bound (`gt` or `ge`) and ONE
upper bound (`lt` or `le`).

Run this app:
-------------
    uvicorn 01_numeric_validation:app --reload
Then open: http://127.0.0.1:8000/docs
"""

import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="01 - Numeric Validation")


class ProductNumericPDF(BaseModel):
    """Exact constraint combination shown in the PDF."""

    price: float = Field(
        gt=0,
        ge=1,
        lt=1000,
        le=999,
        description="Must satisfy all bounds (effectively 1 <= price <= 999).",
    )


class ProductOrder(BaseModel):
    """Practical numeric validation using all numeric Field attributes."""

    # Quantity must be an integer >= 1 and <= 100
    quantity: int = Field(ge=1, le=100, description="Order quantity (1 to 100)")

    # Discount percentage: strictly > 0 and < 100, and in steps of 5 (5, 10, 15...)
    discount_percent: float = Field(
        gt=0,
        lt=100,
        multiple_of=5,
        allow_inf_nan=False,
        description="Discount in multiples of 5 between 0 and 100 (exclusive)",
    )

    # Weight in kg: must be > 0 and disallow Infinity / NaN
    weight_kg: float = Field(
        gt=0,
        allow_inf_nan=False,
        description="Positive finite weight in kilograms",
    )


@app.post("/pdf-numeric")
async def test_pdf_numeric(data: ProductNumericPDF):
    """
    Test payload (valid):
        {"price": 50.5}

    Test payload (invalid -> 422 error):
        {"price": 0.5}   # fails ge=1
        {"price": 999.5} # fails le=999
    """
    return {"message": "Valid numeric price", "data": data}


@app.post("/order-numeric")
async def test_order_numeric(order: ProductOrder):
    """
    Test payload (valid):
        {"quantity": 3, "discount_percent": 15, "weight_kg": 2.5}

    Test payload (invalid -> 422 error):
        {"quantity": 0, "discount_percent": 12, "weight_kg": -1}
    """
    return {"message": "Valid numeric order", "order": order}


if __name__ == "__main__":
    uvicorn.run("01_numeric_validation:app", host="0.0.0.0", port=8000, reload=True)
