"""
4. List / Set / Tuple Validation in Pydantic
============================================

Pydantic validates both the container (number of items) and every element inside
the container.

Collection Types Covered:
-------------------------
- `List[T]`  -> Ordered collection; duplicates are allowed.
- `Set[T]`   -> Unordered collection; Pydantic automatically removes duplicates
                (or converts incoming JSON list into a Python `set`).
- `Tuple[...]` -> Fixed-structure or variable-length immutable sequence:
                  * `Tuple[str, int]`   -> exactly 2 items: (str, int)
                  * `Tuple[str, ...]`   -> any number of `str` items (can use min/max_length)

Field Constraints Covered:
--------------------------
- `min_length` -> Minimum number of items in the collection
- `max_length` -> Maximum number of items in the collection

Note:
-----
In Python 3.9+, you can also write `list[str]`, `set[str]`, `tuple[str, ...]`
instead of importing `List`, `Set`, `Tuple` from `typing`. Both work in Pydantic v2.

Run this app:
-------------
    uvicorn 04_collection_validation:app --reload
Then open: http://127.0.0.1:8000/docs
"""

from typing import List, Set, Tuple

import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="04 - List / Set / Tuple Validation")


class ProductCreate(BaseModel):
    # List: keeps order, allows duplicates, must have 1 to 5 tags
    tags: List[str] = Field(
        min_length=1,
        max_length=5,
        description="1 to 5 product tags",
    )

    # Set: unique items only, must have 1 to 10 categories
    categories: Set[str] = Field(
        min_length=1,
        max_length=10,
        description="1 to 10 unique category names",
    )

    # Tuple (variable length): 1 to 3 image URLs/names
    gallery: Tuple[str, ...] = Field(
        default=("default.png",),
        min_length=1,
        max_length=3,
        description="1 to 3 image filenames",
    )

    # Tuple (fixed types): e.g., (width, height) in pixels
    dimensions_px: Tuple[int, int] = Field(
        default=(800, 600),
        description="Exact 2-item tuple: (width, height)",
    )


@app.post("/products/collections")
async def create_product_collections(product: ProductCreate):
    """
    Test payload (valid):
        {
            "tags": ["electronics", "sale"],
            "categories": ["accessories", "pc", "pc"],
            "gallery": ["front.jpg", "back.jpg"],
            "dimensions_px": [1024, 768]
        }
    Notice that `"pc"` repeated in `categories` becomes a single `"pc"` in the `set`!

    Test payload (invalid -> 422 error):
        {
            "tags": [],
            "categories": ["one"],
            "dimensions_px": [1024]
        }
    """
    return {
        "message": "Valid collection fields",
        "tags": product.tags,
        "categories": sorted(product.categories),
        "gallery": product.gallery,
        "dimensions_px": product.dimensions_px,
    }


if __name__ == "__main__":
    uvicorn.run("04_collection_validation:app", host="0.0.0.0", port=8000, reload=True)
