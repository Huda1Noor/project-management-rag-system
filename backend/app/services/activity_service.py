
from sqlalchemy.orm import Session
from app.models.activity import Activity


def log_activity(
    db: Session,
    user_id: int,
    user_name: str,
    action: str,
    description: str,
    project_id: int = None,
    task_id: int = None
):
    activity = Activity(
        user_id=user_id,
        user_name=user_name,
        action=action,
        description=description,
        project_id=project_id,
        task_id=task_id
    )

    db.add(activity)
    db.commit()

    return activity
