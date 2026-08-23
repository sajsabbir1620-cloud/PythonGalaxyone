import os
import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from typing import Optional

from app.config import settings
from app.api.v1.router import api_router
from app.db.database import engine, Base

# Create database tables automatically
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    docs_url="/docs",
    redoc_url="/redoc"
)

# --- Global Error Handler ---
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    # Prints the full error details directly in your PyCharm terminal
    print(f"\n🔥 [SERVER ERROR]: {str(exc)}\n")
    return JSONResponse(
        status_code=500,
        content={
            "detail": "An internal server error occurred.",
            "error_message": str(exc)
        },
    )

# --- Configure CORS Middleware ---
origins = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5173",
    "*"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- User Registration Model with Email & Phone ---
class UserRegister(BaseModel):
    username: str
    password: str
    email: EmailStr
    phone_number: Optional[str] = None

@app.post("/register", tags=["Authentication"])
def register_user(user_data: UserRegister):
    # Save user_data to database here
    return {
        "message": "User registered successfully!",
        "user": {
            "username": user_data.username,
            "email": user_data.email,
            "phone_number": user_data.phone_number
        }
    }

# Include API Router
app.include_router(api_router, prefix="/api/v1")


@app.get("/", tags=["Health Check"])
def root():
    return {"message": f"Welcome to {settings.PROJECT_NAME} API v{settings.VERSION}"}


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)