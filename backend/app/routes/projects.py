from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.database import get_db
from app.models import Project
from app.schemas import ProjectCreate, ProjectUpdate, ProjectOut
from app.services import refresh_project_progress
from app.services.activity_service import record_activity
router = APIRouter(tags=["Projects"])

@router.post("/projects", response_model=ProjectOut, status_code=201)
def create_project(payload: ProjectCreate, db: Session = Depends(get_db)):
    obj = Project(**payload.model_dump()); db.add(obj); db.commit(); db.refresh(obj)
    record_activity(db, "project_created", f"Project '{obj.name}' was created", obj.id)
    return obj

@router.get("/projects", response_model=list[ProjectOut])
def list_projects(status: str | None = None, search: str | None = None,
                  archived: bool = False, page: int = Query(1, ge=1),
                  page_size: int = Query(20, ge=1, le=100), db: Session = Depends(get_db)):
    q = db.query(Project).filter(Project.is_archived == archived)
    if status: q = q.filter(Project.status == status)
    if search: q = q.filter(or_(Project.name.ilike(f"%{search}%"), Project.description.ilike(f"%{search}%")))
    return q.order_by(Project.updated_at.desc()).offset((page-1)*page_size).limit(page_size).all()

@router.get("/projects/{project_id}", response_model=ProjectOut)
def get_project(project_id: int, db: Session = Depends(get_db)):
    obj = db.get(Project, project_id)
    if not obj: raise HTTPException(404, "Project not found")
    refresh_project_progress(db, project_id); db.commit(); db.refresh(obj); return obj

@router.patch("/projects/{project_id}", response_model=ProjectOut)
def update_project(project_id: int, payload: ProjectUpdate, db: Session = Depends(get_db)):
    obj = db.get(Project, project_id)
    if not obj: raise HTTPException(404, "Project not found")
    for key, value in payload.model_dump(exclude_unset=True).items(): setattr(obj, key, value)
    db.commit(); db.refresh(obj)
    record_activity(db, "project_updated", f"Project '{obj.name}' was updated", obj.id)
    return obj

@router.post("/projects/{project_id}/archive", response_model=ProjectOut)
def archive_project(project_id: int, db: Session = Depends(get_db)):
    obj = db.get(Project, project_id)
    if not obj: raise HTTPException(404, "Project not found")
    obj.is_archived = True; db.commit(); db.refresh(obj)
    record_activity(db, "project_archived", f"Project '{obj.name}' was archived", obj.id)
    return obj

@router.post("/projects/{project_id}/restore", response_model=ProjectOut)
def restore_project(project_id: int, db: Session = Depends(get_db)):
    obj = db.get(Project, project_id)
    if not obj: raise HTTPException(404, "Project not found")
    obj.is_archived = False; db.commit(); db.refresh(obj); return obj

@router.delete("/projects/{project_id}", status_code=204)
def delete_project(project_id: int, db: Session = Depends(get_db)):
    obj = db.get(Project, project_id)
    if not obj: raise HTTPException(404, "Project not found")
    db.delete(obj); db.commit()
