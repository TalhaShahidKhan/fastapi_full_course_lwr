"""
Configuration Module: Database, Password Hashing, and Custom JWT
================================================================

This module centralizes:
1. SQLite Database Config (SQLAlchemy engine, SessionLocal, Base)
2. Custom Password Hashing Config (PBKDF2-HMAC-SHA256 using Python stdlib)
3. Custom JWT Config & Token Helpers (HS256 using Python stdlib)

No third-party auth or JWT libraries are used.
"""

import base64
import hashlib
import hmac
import json
import os
import time
from typing import Any, Dict

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# ---------------------------------------------------------------------------
# 1. Database Configuration (SQLite)
# ---------------------------------------------------------------------------
DATABASE_URL = "sqlite:///./auth.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # Required for SQLite with FastAPI
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# ---------------------------------------------------------------------------
# 2. Password Hashing Configuration (PBKDF2-HMAC-SHA256)
# ---------------------------------------------------------------------------
PASSWORD_HASH_ALGORITHM = "sha256"
PASSWORD_HASH_ITERATIONS = 100_000
SALT_BYTES = 16


def hash_password(plain_password: str) -> str:
    """
    Hash a plain-text password with a random 16-byte salt using PBKDF2-HMAC-SHA256.
    Stored format: `<salt_hex>$<hash_hex>`
    """
    salt = os.urandom(SALT_BYTES)
    derived_key = hashlib.pbkdf2_hmac(
        PASSWORD_HASH_ALGORITHM,
        plain_password.encode("utf-8"),
        salt,
        PASSWORD_HASH_ITERATIONS,
    )
    return f"{salt.hex()}${derived_key.hex()}"


def verify_password(plain_password: str, stored_hash: str) -> bool:
    """
    Verify a plain-text password against the stored `<salt_hex>$<hash_hex>` string
    using constant-time comparison (`hmac.compare_digest`).
    """
    try:
        salt_hex, expected_hex = stored_hash.split("$", 1)
        salt = bytes.fromhex(salt_hex)
        expected_key = bytes.fromhex(expected_hex)
    except ValueError:
        return False

    derived_key = hashlib.pbkdf2_hmac(
        PASSWORD_HASH_ALGORITHM,
        plain_password.encode("utf-8"),
        salt,
        PASSWORD_HASH_ITERATIONS,
    )
    return hmac.compare_digest(derived_key, expected_key)


# ---------------------------------------------------------------------------
# 3. Custom JWT Configuration (HS256)
# ---------------------------------------------------------------------------
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "change-this-super-secret-key-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def _b64url_encode(data: bytes) -> str:
    """URL-safe Base64 encoding without padding (`=`), as required by JWT (RFC 7519)."""
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(encoded: str) -> bytes:
    """URL-safe Base64 decoding that restores stripped `=` padding."""
    padding = "=" * (-len(encoded) % 4)
    return base64.urlsafe_b64decode(encoded + padding)


def _sign_hs256(signing_input: bytes) -> str:
    """Create an HMAC-SHA256 signature and return it as a Base64URL string."""
    signature = hmac.new(
        SECRET_KEY.encode("utf-8"),
        signing_input,
        hashlib.sha256,
    ).digest()
    return _b64url_encode(signature)


def create_access_token(
    subject: str,
    extra_claims: Dict[str, Any] | None = None,
    expires_minutes: int = ACCESS_TOKEN_EXPIRE_MINUTES,
) -> str:
    """
    Build and sign a custom HS256 JWT: `<header_b64>.<payload_b64>.<signature_b64>`.
    """
    now = int(time.time())
    header = {"alg": ALGORITHM, "typ": "JWT"}
    payload: Dict[str, Any] = {
        "sub": subject,
        "iat": now,
        "exp": now + (expires_minutes * 60),
    }
    if extra_claims:
        payload.update(extra_claims)

    header_b64 = _b64url_encode(
        json.dumps(header, separators=(",", ":")).encode("utf-8")
    )
    payload_b64 = _b64url_encode(
        json.dumps(payload, separators=(",", ":")).encode("utf-8")
    )
    signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
    signature_b64 = _sign_hs256(signing_input)
    return f"{header_b64}.{payload_b64}.{signature_b64}"


def verify_access_token(token: str) -> Dict[str, Any]:
    """
    Verify a custom HS256 JWT's structure, algorithm, signature, and expiration.
    Raises `ValueError` with a descriptive message if invalid or expired.
    """
    parts = token.split(".")
    if len(parts) != 3:
        raise ValueError("Invalid token format")

    header_b64, payload_b64, signature_b64 = parts

    # 1. Verify HMAC-SHA256 signature in constant time
    signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
    expected_sig = _sign_hs256(signing_input)
    if not hmac.compare_digest(signature_b64, expected_sig):
        raise ValueError("Invalid token signature")

    # 2. Decode header and payload
    try:
        header = json.loads(_b64url_decode(header_b64).decode("utf-8"))
        payload = json.loads(_b64url_decode(payload_b64).decode("utf-8"))
    except Exception as exc:
        raise ValueError("Malformed token encoding") from exc

    if header.get("alg") != ALGORITHM or header.get("typ") != "JWT":
        raise ValueError("Unsupported token header")

    # 3. Check expiration (`exp`)
    exp = payload.get("exp")
    if not isinstance(exp, int) or int(time.time()) >= exp:
        raise ValueError("Token has expired")

    if not payload.get("sub"):
        raise ValueError("Token missing subject")

    return payload
