"""
2. String Validation in Pydantic (`str`)
========================================

Pydantic's `Field()` lets you validate string length and exact format using
regular expressions (regex).

Field Constraints Covered:
--------------------------
- `min_length` -> Minimum number of characters allowed
- `max_length` -> Maximum number of characters allowed
- `pattern`    -> Regular expression (regex) the string must match

Regex Breakdown (`^[a-z0-9-]+$`):
---------------------------------
- `^`        -> Start of the string
- `[a-z0-9-]`-> Only lowercase English letters (`a-z`), digits (`0-9`),
                and hyphen (`-`) are allowed
- `+`        -> One or more matching characters must be present (cannot be empty)
- `$`        -> End of the string

Examples for `slug`:
--------------------
- Valid:   `"wireless-mouse"`, `"product-101"`, `"laptop"`
- Invalid: `"Wireless-Mouse"` (uppercase), `"my product"` (space), `"item_1"` (underscore)

Run this app:
-------------
    uvicorn 02_string_validation:app --reload
Then open: http://127.0.0.1:8000/docs
"""

import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="02 - String Validation")


class ProductString(BaseModel):
    name: str = Field(
        min_length=3,
        max_length=100,
        description="Product name between 3 and 100 characters",
    )
    slug: str = Field(
        pattern=r"^[a-z0-9-]+$",
        description="URL-friendly slug: lowercase letters, digits, and hyphens only",
    )


@app.post("/products/string-check")
async def create_product_string(product: ProductString):
    """
    Test payload (valid):
        {
            "name": "Mechanical Keyboard",
            "slug": "mechanical-keyboard-2026"
        }

    Test payload (invalid -> 422 error):
        {
            "name": "ab",
            "slug": "Mechanical Keyboard!"
        }
    """
    return {"message": "Valid string fields", "product": product}


if __name__ == "__main__":
    uvicorn.run("02_string_validation:app", host="0.0.0.0", port=8000, reload=True)
