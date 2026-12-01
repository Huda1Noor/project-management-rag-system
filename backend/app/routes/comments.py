
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.comment import Comment
from app.models.project import Task
from app.schemas.comment import CommentCreate, CommentResponse
from app.services.activity_service import record_activity

router = APIRouter(prefix="/tasks", tags=["Comments"])


@router.post("/{task_id}/comments", response_model=CommentResponse)
def add_comment(
    task_id: int,
    data: CommentCreate,
    db: Session = Depends(get_db)
):
    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    comment = Comment(
        task_id=task_id,
        user_id=data.user_id,
        user_name=data.user_name,
        content=data.content
    )

    db.add(comment)
    db.commit()
    db.refresh(comment)
    record_activity(db, "comment_added", f"Commented on task '{task.title}'", task.project_id, task.id, data.user_id, data.user_name)

    return comment


@router.get("/{task_id}/comments", response_model=list[CommentResponse])
def get_comments(
    task_id: int,
    db: Session = Depends(get_db)
):
    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    return db.query(Comment).filter(
        Comment.task_id == task_id
    ).order_by(Comment.created_at.desc()).all()


@router.delete("/comments/{comment_id}")
def delete_comment(
    comment_id: int,
    db: Session = Depends(get_db)
):
    comment = db.query(Comment).filter(
        Comment.id == comment_id
    ).first()

    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")

    task = db.get(Task, comment.task_id)
    db.delete(comment)
    db.commit()
    if task:
        record_activity(db, "comment_deleted", f"A comment by {comment.user_name} was removed from task '{task.title}'", task.project_id, task.id, comment.user_id, comment.user_name)

    return {"message": "Comment deleted successfully"}
