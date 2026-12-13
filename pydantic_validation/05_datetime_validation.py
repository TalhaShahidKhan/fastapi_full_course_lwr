"""
5. Date / Time Validation in Pydantic
=====================================

Key Rules from the PDF:
-----------------------
1. There are NO direct `Field()` constraints like "must be future date".
   Instead, use `@field_validator(...)` for business-rule date checks.
2. Pydantic automatically parses ISO-8601 strings (like `"2027-12-31"`) into
   Python `datetime.date` (or `datetime.datetime`) objects and rejects invalid
   calendar dates (like `"2026-02-30"` or `"not-a-date"`).

Run this app:
-------------
    uvicorn 05_datetime_validation:app --reload
Then open: http://127.0.0.1:8000/docs
"""

from datetime import date, datetime

import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel, field_validator

app = FastAPI(title="05 - Date / Time Validation")


class Product(BaseModel):
    expiry_date: date

    @field_validator("expiry_date")
    @classmethod
    def must_be_future(cls, v: date) -> date:
        """Ensure the expiry date is strictly after today's date."""
        if v <= date.today():
            raise ValueError("Expiry must be future date")
        return v


class EventSchedule(BaseModel):
    """Extra example showing `datetime` parsing + validation."""

    title: str
    starts_at: datetime

    @field_validator("starts_at")
    @classmethod
    def must_not_be_past(cls, v: datetime) -> datetime:
        # Compare naive/aware safely if timezone-naive ISO string is sent
        now = datetime.now(tz=v.tzinfo)
        if v <= now:
            raise ValueError("Event start time must be in the future")
        return v


@app.post("/products/expiry-check")
async def check_product_expiry(product: Product):
    """
    Test payload (valid — use any future date):
        {"expiry_date": "2028-01-15"}

    Test payload (invalid -> 422 error):
        {"expiry_date": "2020-01-01"}  # fails must_be_future
        {"expiry_date": "2027-02-30"}  # invalid calendar date
    """
    return {
        "message": "Valid future expiry date",
        "expiry_date": product.expiry_date.isoformat(),
        "days_remaining": (product.expiry_date - date.today()).days,
    }


@app.post("/events/schedule")
async def create_event(event: EventSchedule):
    """
    Test payload (valid — use any future ISO datetime):
        {"title": "FastAPI Workshop", "starts_at": "2028-05-01T10:30:00"}
    """
    return {"message": "Event scheduled", "event": event}


if __name__ == "__main__":
    uvicorn.run("05_datetime_validation:app", host="0.0.0.0", port=8000, reload=True)
