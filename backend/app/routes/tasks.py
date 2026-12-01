from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_
from app.database import get_db
from app.models import Task, Project, TeamMember
from app.schemas import TaskCreate, TaskUpdate, TaskOut
from app.services.activity_service import record_activity
from app.services import ensure_project, ensure_member, refresh_project_progress
router = APIRouter(tags=["Tasks"])

def serialize_task(task: Task):
    data = TaskOut.model_validate(task).model_dump()
    data["assignee_name"] = task.assignee.full_name if task.assignee else None
    return data

@router.post("/tasks", response_model=TaskOut, status_code=201)
def create_task(payload: TaskCreate, db: Session = Depends(get_db)):
    ensure_project(db, payload.project_id); ensure_member(db, payload.assignee_id)
    obj = Task(**payload.model_dump()); db.add(obj); db.flush()
    refresh_project_progress(db, obj.project_id); db.commit(); db.refresh(obj)
    record_activity(db, "task_created", f"Task '{obj.title}' was created", obj.project_id, obj.id)
    return serialize_task(obj)

@router.get("/tasks")
def list_tasks(project_id: int | None = None, assignee_id: int | None = None,
              assignee_name: str | None = None, status: str | None = None,
              priority: str | None = None, search: str | None = None,
              overdue: bool = False, page: int = Query(1, ge=1),
              page_size: int = Query(20, ge=1, le=100), db: Session = Depends(get_db)):
    q = db.query(Task).options(joinedload(Task.assignee)).join(Project).filter(Project.is_archived == False)
    if project_id is not None: q = q.filter(Task.project_id == project_id)
    if assignee_id is not None: q = q.filter(Task.assignee_id == assignee_id)
    if assignee_name: q = q.join(TeamMember, Task.assignee_id == TeamMember.id).filter(TeamMember.full_name.ilike(f"%{assignee_name}%"))
    if status: q = q.filter(Task.status == status)
    if priority: q = q.filter(Task.priority == priority)
    if search: q = q.filter(or_(Task.title.ilike(f"%{search}%"), Task.description.ilike(f"%{search}%")))
    if overdue: q = q.filter(Task.due_date < date.today(), Task.status != "completed")
    rows = q.order_by(Task.due_date.asc().nullslast(), Task.created_at.desc()).offset((page-1)*page_size).limit(page_size).all()
    return [serialize_task(row) for row in rows]

@router.get("/tasks/{task_id}")
def get_task(task_id: int, db: Session = Depends(get_db)):
    obj = db.query(Task).options(joinedload(Task.assignee)).filter(Task.id == task_id).first()
    if not obj: raise HTTPException(404, "Task not found")
    return serialize_task(obj)

@router.patch("/tasks/{task_id}")
def update_task(task_id: int, payload: TaskUpdate, db: Session = Depends(get_db)):
    obj = db.get(Task, task_id)
    if not obj: raise HTTPException(404, "Task not found")
    data = payload.model_dump(exclude_unset=True)
    if "project_id" in data: ensure_project(db, data["project_id"])
    if "assignee_id" in data: ensure_member(db, data["assignee_id"])
    old_project_id = obj.project_id; old_assignee = obj.assignee_id
    for key, value in data.items(): setattr(obj, key, value)
    db.flush(); refresh_project_progress(db, old_project_id)
    if obj.project_id != old_project_id: refresh_project_progress(db, obj.project_id)
    db.commit(); db.refresh(obj)
    obj = db.query(Task).options(joinedload(Task.assignee)).filter(Task.id == task_id).first()
    if "assignee_id" in data and data["assignee_id"] != old_assignee:
        who = obj.assignee.full_name if obj.assignee else "nobody (unassigned)"
        record_activity(db, "task_assigned", f"Task '{obj.title}' assigned to {who}", obj.project_id, obj.id)
    changed = ", ".join(f"{k}={v}" for k, v in data.items())
    record_activity(db, "task_updated", f"Task '{obj.title}' updated ({changed})", obj.project_id, obj.id)
    return serialize_task(obj)

@router.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    obj = db.get(Task, task_id)
    if not obj: raise HTTPException(404, "Task not found")
    project_id = obj.project_id; title = obj.title; db.delete(obj); db.flush(); refresh_project_progress(db, project_id); db.commit()
    record_activity(db, "task_deleted", f"Task '{title}' was deleted", project_id)
