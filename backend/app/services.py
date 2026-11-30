from sqlalchemy import func
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models import Project, Task, TeamMember

def ensure_project(db: Session, project_id: int) -> Project:
    obj = db.get(Project, project_id)
    if not obj: raise HTTPException(404, "Project not found")
    return obj

def ensure_member(db: Session, member_id: int | None) -> TeamMember | None:
    if member_id is None: return None
    member = db.get(TeamMember, member_id)
    if not member: raise HTTPException(404, "Team member not found")
    if not member.is_active: raise HTTPException(400, "Cannot assign a task to an inactive team member")
    return member

def refresh_project_progress(db: Session, project_id: int) -> None:
    project = db.get(Project, project_id)
    if not project: return
    total = db.query(func.count(Task.id)).filter(Task.project_id == project_id).scalar() or 0
    completed = db.query(func.count(Task.id)).filter(Task.project_id == project_id, Task.status == "completed").scalar() or 0
    project.progress = round(completed / total * 100, 1) if total else 0.0
    # Progress is derived data. It must not silently change the user-selected project status.
    db.flush()
