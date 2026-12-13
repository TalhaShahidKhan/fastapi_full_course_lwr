"""
6. Specialized Types (Built-in Validation)
==========================================

Pydantic provides ready-to-use types that automatically validate common real-world
formats without writing regexes yourself.

Types Covered (from PDF):
-------------------------
- `EmailStr`      -> Validates email syntax (requires `pip install email-validator`
                     or `pip install "pydantic[email]"`)
- `HttpUrl`       -> Must be a valid HTTP or HTTPS URL (`http://` or `https://`)
- `AnyUrl`        -> Any valid URL scheme (e.g., `http://`, `ftp://`, `ws://`)
- `IPvAnyAddress` -> Valid IPv4 (`192.168.1.1`) or IPv6 (`::1`) address
- `UUID`          -> Valid UUID string (e.g., `"550e8400-e29b-41d4-a716-446655440000"`)
- `FilePath`      -> Path that MUST exist on the server's local disk and be a FILE
- `DirectoryPath` -> Path that MUST exist on the server's local disk and be a DIRECTORY

Important Gotcha for `FilePath` & `DirectoryPath`:
--------------------------------------------------
Unlike `EmailStr` or `HttpUrl` (which only check string format), `FilePath` and
`DirectoryPath` actually check your machine's filesystem when validating!
So if you test `/users/with-paths` with `/home/user/resume.pdf`, that file and
directory must exist on your computer, otherwise Pydantic returns a 422 error.
For convenient API testing without creating local files, `/users/network-only`
uses the first 5 types.

Run this app:
-------------
    uvicorn 06_specialized_types:app --reload
Then open: http://127.0.0.1:8000/docs
"""

from pathlib import Path
from uuid import UUID

import uvicorn
from fastapi import FastAPI
from pydantic import (
    AnyUrl,
    BaseModel,
    DirectoryPath,
    EmailStr,
    FilePath,
    HttpUrl,
    IPvAnyAddress,
)

app = FastAPI(title="06 - Specialized Built-in Types")


class UserNetworkProfile(BaseModel):
    """Format-validated network/identity types (no local filesystem check)."""

    email: EmailStr
    website: HttpUrl
    portfolio_url: AnyUrl
    server_ip: IPvAnyAddress
    user_uuid: UUID


class UserCreate(BaseModel):
    """Exact model from the PDF with all 7 specialized types."""

    email: EmailStr
    website: HttpUrl
    portfolio_url: AnyUrl
    server_ip: IPvAnyAddress
    user_uuid: UUID
    resume_file: FilePath
    upload_directory: DirectoryPath


@app.post("/users/network-only")
async def create_user_network(user: UserNetworkProfile):
    """
    Easy-to-test endpoint (no local file creation needed).

    Test payload (valid):
        {
            "email": "rabbil@example.com",
            "website": "https://zatiq.com",
            "portfolio_url": "ftp://files.example.com/project",
            "server_ip": "192.168.1.1",
            "user_uuid": "550e8400-e29b-41d4-a716-446655440000"
        }
    """
    return {
        "message": "Valid specialized network/identity types",
        "email": user.email,
        "website": str(user.website),
        "portfolio_url": str(user.portfolio_url),
        "server_ip": str(user.server_ip),
        "user_uuid": str(user.user_uuid),
    }


@app.post("/users/with-paths")
async def create_user_with_paths(user: UserCreate):
    """
    Full PDF model including `FilePath` and `DirectoryPath`.

    Before testing in Swagger UI, make sure `resume_file` points to an existing
    file on your system and `upload_directory` points to an existing directory
    (for example, a file and folder inside this repo).

    PDF example JSON:
        {
            "email": "rabbil@example.com",
            "website": "https://zatiq.com",
            "portfolio_url": "ftp://files.example.com/project",
            "server_ip": "192.168.1.1",
            "user_uuid": "550e8400-e29b-41d4-a716-446655440000",
            "resume_file": "/home/user/resume.pdf",
            "upload_directory": "/home/user/uploads"
        }
    """
    return {
        "message": "All 7 specialized types validated (including local paths)",
        "email": user.email,
        "resume_exists": Path(user.resume_file).is_file(),
        "upload_dir_exists": Path(user.upload_directory).is_dir(),
    }


if __name__ == "__main__":
    uvicorn.run("06_specialized_types:app", host="0.0.0.0", port=8000, reload=True)
