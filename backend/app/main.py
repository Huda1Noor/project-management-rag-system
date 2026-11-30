
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine

# Import all models before create_all
from app.models import Project, Task, Comment, Activity

# Import routers
from app.routes.comments import router as comments_router
from app.routes.activities import router as activities_router
from app.routes.rag import router as rag_router


app = FastAPI(
    title="Project Management System",
    description="Collaborative Project Management API",
    version="1.0.0"
)


# CORS configuration for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Create database tables
Base.metadata.create_all(bind=engine)


# Register API routers
app.include_router(comments_router)
app.include_router(activities_router)
app.include_router(rag_router)


@app.get("/")
def home():
    return {
        "message": "Project Management API is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }
