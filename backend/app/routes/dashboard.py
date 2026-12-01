from datetime import date
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models import Project, Task, TeamMember
router = APIRouter(tags=["Dashboard"])

@router.get("/dashboard/summary")
def dashboard_summary(db: Session = Depends(get_db)):
    projects=db.query(Project).filter(Project.is_archived == False)
    tasks=db.query(Task).join(Project).filter(Project.is_archived == False)
    count=lambda q: q.scalar() or 0
    total_projects=count(projects.with_entities(func.count(Project.id)))
    total_tasks=count(tasks.with_entities(func.count(Task.id)))
    completed_tasks=count(tasks.filter(Task.status=="completed").with_entities(func.count(Task.id)))
    pending_tasks=total_tasks-completed_tasks
    by_status=db.query(Task.status,func.count(Task.id)).join(Project).filter(Project.is_archived==False).group_by(Task.status).all()
    by_priority=db.query(Task.priority,func.count(Task.id)).join(Project).filter(Project.is_archived==False,Task.status!="completed").group_by(Task.priority).all()
    workload=db.query(TeamMember.id,TeamMember.full_name,func.count(Task.id)).outerjoin(Task, (Task.assignee_id==TeamMember.id)&(Task.status!="completed")).group_by(TeamMember.id,TeamMember.full_name).all()
    recent=db.query(Task).join(Project).filter(Project.is_archived==False).order_by(Task.updated_at.desc()).limit(6).all()
    return {
      "total_projects":total_projects,
      "active_projects":count(projects.filter(Project.status=="active").with_entities(func.count(Project.id))),
      "completed_projects":count(projects.filter(Project.status=="completed").with_entities(func.count(Project.id))),
      "planned_projects":count(projects.filter(Project.status=="planned").with_entities(func.count(Project.id))),
      "on_hold_projects":count(projects.filter(Project.status=="on_hold").with_entities(func.count(Project.id))),
      "total_tasks":total_tasks,"completed_tasks":completed_tasks,"pending_tasks":pending_tasks,
      "overdue_tasks":count(tasks.filter(Task.due_date<date.today(),Task.status!="completed").with_entities(func.count(Task.id))),
      "task_status_breakdown":[{"status":s,"count":c} for s,c in by_status],
      "priority_breakdown":[{"priority":p,"count":c} for p,c in by_priority],
      "workload":[{"assignee_id":i,"assignee":n,"pending_tasks":c} for i,n,c in workload],
      "recent_tasks":[{"id":t.id,"title":t.title,"status":t.status,"priority":t.priority,"updated_at":t.updated_at.isoformat()} for t in recent]
    }
