import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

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

# --- Step 4: Configure CORS Middleware ---
# Define allowed domains (origins) for your frontend clients
origins = [
    "http://localhost:3000",      # Local React / Next.js dev server
    "http://localhost:5173",      # Local Vite / Vue dev server
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5173",
    # "https://yourfrontend.com", # Add your live production domain here
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,            # Permits requests from these domains
    allow_credentials=True,           # Allows cookies / Authorization headers
    allow_methods=["*"],              # Allows GET, POST, PUT, DELETE, OPTIONS
    allow_headers=["*"],              # Allows headers like Content-Type and Authorization
)

# Include API Router
app.include_router(api_router, prefix="/api/v1")


@app.get("/", tags=["Health Check"])
def root():
    return {"message": f"Welcome to {settings.PROJECT_NAME} API v{settings.VERSION}"}


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)