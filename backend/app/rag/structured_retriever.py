"""Structured SQL retrieval owned by Amna. Returns JSON-safe dictionaries, never ORM instances."""
from datetime import date
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload
from app.models import Project, Task, TeamMember

def _task_dict(t: Task):
    return {"id":t.id,"title":t.title,"description":t.description,"project_id":t.project_id,
            "project_name":t.project.name if t.project else None,"assignee_id":t.assignee_id,
            "assignee_name":t.assignee.full_name if t.assignee else None,"status":t.status,
            "priority":t.priority,"due_date":t.due_date.isoformat() if t.due_date else None,
            "source_ref":f"task:{t.id}","source_type":"task"}

def _project_dict(p: Project):
    return {"id":p.id,"name":p.name,"description":p.description,"status":p.status,
            "deadline":p.deadline.isoformat() if p.deadline else None,"progress":p.progress,
            "source_ref":f"project:{p.id}","source_type":"project"}

def tasks_by_assignee(db: Session, assignee_id: int|None=None, assignee_name: str|None=None):
    q=db.query(Task).options(joinedload(Task.project),joinedload(Task.assignee))
    if assignee_id is not None: q=q.filter(Task.assignee_id==assignee_id)
    elif assignee_name: q=q.join(TeamMember).filter(func.lower(TeamMember.full_name)==assignee_name.strip().lower())
    else: return []
    return [_task_dict(t) for t in q.order_by(Task.due_date.asc()).all()]

def tasks_by_status(db: Session, status: str):
    return [_task_dict(t) for t in db.query(Task).options(joinedload(Task.project),joinedload(Task.assignee)).filter(Task.status==status).all()]

def overdue_tasks(db: Session, assignee_id: int|None=None, assignee_name: str|None=None):
    q=db.query(Task).options(joinedload(Task.project),joinedload(Task.assignee)).filter(Task.due_date<date.today(),Task.status!="completed")
    if assignee_id is not None: q=q.filter(Task.assignee_id==assignee_id)
    if assignee_name: q=q.join(TeamMember).filter(func.lower(TeamMember.full_name)==assignee_name.strip().lower())
    return [_task_dict(t) for t in q.order_by(Task.due_date.asc()).all()]

def project_progress(db: Session, project_id: int):
    p=db.get(Project,project_id)
    if not p: return None
    total=db.query(func.count(Task.id)).filter(Task.project_id==project_id).scalar() or 0
    completed=db.query(func.count(Task.id)).filter(Task.project_id==project_id,Task.status=="completed").scalar() or 0
    return {**_project_dict(p),"total_tasks":total,"completed_tasks":completed,"progress_percent":round(completed/total*100,1) if total else 0}

def project_by_name(db: Session, name: str):
    rows=db.query(Project).filter(Project.name.ilike(f"%{name.strip()}%"),Project.is_archived==False).order_by(Project.name).all()
    return [_project_dict(p) for p in rows]

def projects_without_tasks(db: Session):
    rows=db.query(Project).outerjoin(Task).filter(Task.id.is_(None),Project.is_archived==False).all()
    return [_project_dict(p) for p in rows]

def member_with_most_pending_tasks(db: Session):
    row=db.query(TeamMember,func.count(Task.id).label("pending_count")).join(Task).filter(Task.status!="completed").group_by(TeamMember.id).order_by(func.count(Task.id).desc()).first()
    if not row: return None
    member,count=row
    return {"assignee_id":member.id,"assignee_name":member.full_name,"pending_tasks":count,"source_ref":f"team_member:{member.id}","source_type":"team_member"}

def project_statistics(db: Session):
    counts={status:db.query(func.count(Project.id)).filter(Project.status==status,Project.is_archived==False).scalar() or 0 for status in ("planned","active","completed","on_hold")}
    counts["total"]=sum(counts.values())
    return counts

def workload_summary(db: Session):
    rows=db.query(TeamMember.id,TeamMember.full_name,func.count(Task.id)).outerjoin(Task,(Task.assignee_id==TeamMember.id)&(Task.status!="completed")).group_by(TeamMember.id,TeamMember.full_name).all()
    return [{"assignee_id":i,"assignee_name":n,"pending_tasks":c,"source_ref":f"team_member:{i}","source_type":"team_member"} for i,n,c in rows]
