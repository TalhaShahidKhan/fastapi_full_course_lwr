"""
FastAPI Custom JWT Authentication Application
===========================================

Run from inside `fastapi_authentication_system/`:
    uvicorn main:app --reload
"""

import uvicorn
from fastapi import FastAPI

from config import Base, engine
from models import User  # noqa: F401 - ensures User model is registered on Base
from routes import router as auth_router

# Create SQLite tables on startup if they do not exist yet
Base.metadata.create_all(bind=engine)

app = FastAPI(title="FastAPI Custom JWT Authentication System")

app.include_router(auth_router)


@app.get("/")
async def root():
    return {"message": "Hello API"}


@app.get("/health")
async def health():
    return {"message": "healthy"}


# for development server
if __name__ == "__main__":
    uvicorn.run("main:app", host="localhost", port=8000, reload=True)
