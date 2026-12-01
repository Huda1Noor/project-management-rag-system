from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import text
from app.database import Base, engine
from app.models import Project, Task, TeamMember, Comment, Activity  # noqa: F401
from app.rag.vectorstore import SemanticEmbedding  # noqa: F401
from app.routes.projects import router as projects_router
from app.routes.tasks import router as tasks_router
from app.routes.dashboard import router as dashboard_router
from app.routes.team_members import router as team_members_router
from app.routes.comments import router as comments_router
from app.routes.activities import router as activities_router
from app.routes.rag import router as rag_router

app = FastAPI(
    title="Project Management System",
    description="Collaborative project management with comments, activity history, and RAG assistance",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Importing all models above ensures every table is registered before metadata creation.
with engine.begin() as _conn:
    _conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
Base.metadata.create_all(bind=engine)

for router in (
    projects_router,
    tasks_router,
    dashboard_router,
    team_members_router,
    comments_router,
    activities_router,
    rag_router,
):
    app.include_router(router, prefix="/api")


@app.get("/")
def home():
    return {"message": "Project Management API is running"}


@app.get("/health")
@app.get("/api/health")
def health():
    return {"status": "healthy"}
