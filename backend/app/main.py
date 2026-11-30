from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes.projects import router as projects_router
from app.routes.tasks import router as tasks_router
from app.routes.dashboard import router as dashboard_router
from app.routes.rag import router as rag_router
from app.routes.team_members import router as team_members_router
app=FastAPI(title="Project Management API - Amna Module",version="2.0.0")
app.add_middleware(CORSMiddleware,allow_origins=["http://localhost:5173"],allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
for router in (projects_router,tasks_router,dashboard_router,rag_router,team_members_router): app.include_router(router,prefix="/api")
@app.get("/api/health")
def health(): return {"status":"ok","module":"Amna project and task management"}
