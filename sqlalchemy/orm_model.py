"""
SQLAlchemy ORM Model Properties Details
=======================================

This file demonstrates SQLAlchemy column data types, constraints, defaults,
enums, and relationships when defining ORM models.

Data Types Covered:
-------------------
- Integer         : Whole numbers (e.g., primary keys, counts, foreign keys)
- String(length)  : Variable-length text with a max character limit (VARCHAR)
- Text            : Unlimited / large text (bios, descriptions, articles)
- Boolean         : True / False flags
- Float           : Approximate floating-point numbers
- Numeric(p, s)   : Exact fixed-point decimals (best for money/currency!)
- DateTime        : Date and time timestamps
- Enum            : Fixed set of allowed values backed by a Python `enum.Enum`

Constraints & Controls Covered:
-------------------------------
- primary_key=True : Uniquely identifies each row in the table
- unique=True      : Prevents duplicate values across rows (e.g., emails)
- nullable=False   : Column cannot be NULL / empty (required at DB level)
- nullable=True    : Column is optional and may be NULL (the default)
- index=True       : Creates a database index for faster search/filtering
- default=...      : Value automatically used on INSERT if none is provided
- onupdate=...     : Value automatically updated on every UPDATE
- ForeignKey(...)  : Links this column to a primary key in another table
- relationship(...) : ORM-level link to access related Python objects directly
"""

from datetime import datetime
import enum
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import declarative_base, relationship

# Base class that all ORM models inherit from
DBModel = declarative_base()


# ---------------------------------------------------------------------------
# Enum Example (Controlled / Allowed Values)
# ---------------------------------------------------------------------------
# Using Python's `enum.Enum` restricts the `role` column to only these values.
class UserRole(enum.Enum):
    admin = "admin"
    user = "user"
    manager = "manager"


# ---------------------------------------------------------------------------
# User ORM Model
# ---------------------------------------------------------------------------
class User(DBModel):
    __tablename__ = "users"

    # Column 1: Basic Primary Key (indexed for fast lookups by id)
    id = Column(Integer, primary_key=True, index=True)

    # Column 2: String with max length (100), required, and a default value
    firstname = Column(String(100), nullable=False, default="Guest")

    # Column 3: Unique constraint ensures no two users share the same email
    email = Column(String(255), unique=True, nullable=False)

    # Column 4: Indexed column (search-optimized for queries filtering by mobile)
    mobile = Column(String(20), index=True)

    # Column 5: Boolean flag with default True
    is_active = Column(Boolean, default=True)

    # Column 6: Password (required; store hashed passwords, never plain text)
    password = Column(String(255), nullable=False)

    # Column 7: OTP (optional String; format/expiry can be validated in app/Pydantic)
    otp = Column(String(10), nullable=True)

    # Column 8: DateTime with auto-insert timestamp (note: pass `datetime.utcnow`
    # without parentheses so it runs per insert, not once at startup)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Column 9: Auto-update timestamp (updates automatically whenever row changes)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Column 10: Float value (approximate decimal; okay for general metrics)
    balance = Column(Float, default=0.0)

    # Column 11: Large text (no fixed length limit, ideal for bios/descriptions)
    bio = Column(Text, nullable=True)

    # Column 12: Enum (restricts column to UserRole values, defaults to "user")
    role = Column(Enum(UserRole), default=UserRole.user)

    # Column 13: Foreign Key (links to `id` column of the `profiles` table)
    profile_id = Column(Integer, ForeignKey("profiles.id"))

    # Relationship (ORM level — not a DB column): lets you access `user.profile`
    # directly in Python. Requires a matching `Profile` model with `user` relationship.
    profile = relationship("Profile", back_populates="user")

    # Exact decimal column: Numeric(10, 2) stores up to 10 total digits with
    # 2 decimal places (always prefer Numeric over Float for money/currency!)
    money = Column(Numeric(10, 2), default=0.00)
