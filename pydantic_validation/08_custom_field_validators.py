"""
8 (PDF Section 11). Custom Validation with `@field_validator`
===========================================================

When built-in types and `Field()` rules are not enough, `@field_validator`
lets you write arbitrary Python validation logic for one or more fields.

How `@field_validator` works in Pydantic v2:
--------------------------------------------
- Decorate a method with `@field_validator("field_name")`.
- If validation fails, `raise ValueError("your message")` -> FastAPI converts
  this into a clean `422 Unprocessable Entity` JSON response.
- If validation succeeds, you MUST `return value` (otherwise the field becomes
  `None`!).
- You can also normalize/transform the returned value (e.g., `value.strip()`).

Bonus Tip (Avoiding Repetitive Validators):
-------------------------------------------
Notice in the PDF example below that `name`, `price`, `unit`, and `img_url`
all check `len(value) < 3`. In Pydantic v2, you can pass multiple field names
to a single decorator:
    `@field_validator("name", "price", "unit", "img_url")`
Both styles are shown below so you can compare the exact PDF version with the
DRY (Don't Repeat Yourself) version!

Run this app:
-------------
    uvicorn 08_custom_field_validators:app --reload
Then open: http://127.0.0.1:8000/docs
"""

import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel, field_validator

app = FastAPI(title="08 - Custom @field_validator")


# ---------------------------------------------------------------------------
# Version A: Exact structure from the PDF (individual validators per field)
# ---------------------------------------------------------------------------
class ProductCreate(BaseModel):
    user_id: int
    category_id: int
    name: str
    price: str
    unit: str
    img_url: str

    @field_validator("user_id")
    @classmethod
    def user_id_validator(cls, value: int) -> int:
        if value < 100:
            raise ValueError("User id is less than 100")
        return value

    @field_validator("category_id")
    @classmethod
    def category_id_validator(cls, value: int) -> int:
        if value < 100:
            raise ValueError("Category id is less than 100")
        return value

    @field_validator("name")
    @classmethod
    def name_validator(cls, value: str) -> str:
        if len(value) < 3:
            raise ValueError("Name is less than 3")
        return value

    @field_validator("price")
    @classmethod
    def price_validator(cls, value: str) -> str:
        if len(value) < 3:
            raise ValueError("Price is less than 3")
        return value

    @field_validator("unit")
    @classmethod
    def unit_validator(cls, value: str) -> str:
        if len(value) < 3:
            raise ValueError("Unit is less than 3")
        return value

    @field_validator("img_url")
    @classmethod
    def img_url_validator(cls, value: str) -> str:
        if len(value) < 3:
            raise ValueError("Image url is less than 3")
        return value


# ---------------------------------------------------------------------------
# Version B: Clean DRY version using multi-field `@field_validator` + `info`
# ---------------------------------------------------------------------------
class ProductCreateClean(BaseModel):
    user_id: int
    category_id: int
    name: str
    price: str
    unit: str
    img_url: str

    @field_validator("user_id", "category_id")
    @classmethod
    def check_min_id(cls, value: int, info) -> int:
        if value < 100:
            raise ValueError(f"{info.field_name} must be at least 100")
        return value

    @field_validator("name", "price", "unit", "img_url")
    @classmethod
    def check_min_length(cls, value: str, info) -> str:
        cleaned = value.strip()
        if len(cleaned) < 3:
            raise ValueError(f"{info.field_name} must have at least 3 characters")
        return cleaned


@app.post("/products/custom-pdf")
async def create_product_pdf_style(product: ProductCreate):
    """
    Test payload (valid):
        {
            "user_id": 101,
            "category_id": 205,
            "name": "Wireless Mouse",
            "price": "1250",
            "unit": "pcs",
            "img_url": "https://example.com/mouse.png"
        }

    Test payload (invalid -> 422 error):
        {
            "user_id": 10,
            "category_id": 20,
            "name": "AB",
            "price": "99",
            "unit": "kg",
            "img_url": "a"
        }
    """
    return {"message": "Passed all custom validators", "product": product}


@app.post("/products/custom-clean")
async def create_product_clean_style(product: ProductCreateClean):
    """Same validation rules using shared multi-field validators."""
    return {"message": "Passed DRY custom validators", "product": product}


if __name__ == "__main__":
    uvicorn.run("08_custom_field_validators:app", host="0.0.0.0", port=8000, reload=True)
