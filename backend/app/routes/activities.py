
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.activity import Activity
from app.models.project import Project
from app.schemas.activity import ActivityResponse

router = APIRouter(prefix="/activities", tags=["Activities"])


@router.get("/", response_model=list[ActivityResponse])
def get_activities(
    db: Session = Depends(get_db)
):
    return db.query(Activity).order_by(
        Activity.created_at.desc()
    ).all()


@router.get("/recent", response_model=list[ActivityResponse])
def get_recent_activities(
    db: Session = Depends(get_db),
    limit: int = 10
):
    if limit < 1 or limit > 100:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 100"
        )

    return db.query(Activity).order_by(
        Activity.created_at.desc()
    ).limit(limit).all()


@router.get("/project/{project_id}", response_model=list[ActivityResponse])
def get_project_activities(
    project_id: int,
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(
        Project.id == project_id
    ).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    return db.query(Activity).filter(
        Activity.project_id == project_id
    ).order_by(Activity.created_at.desc()).all()
