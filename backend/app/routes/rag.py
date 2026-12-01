from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.rag import RAGChatRequest, RAGChatResponse
from app.rag.answer import generate_answer
from app.rag import structured_retriever as sr

router = APIRouter(tags=["RAG Assistant"])


@router.post("/rag/chat", response_model=RAGChatResponse)
def chat_with_rag(request: RAGChatRequest, db: Session = Depends(get_db)):
    try:
        result = generate_answer(
            db=db,
            question=request.question,
            project_id=request.project_id,
        )
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return result
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"RAG processing failed: {str(exc)}",
        )


structured_router = APIRouter(
    prefix="/rag/structured",
    tags=["Structured RAG"],
)


@structured_router.get("/tasks-by-assignee")
def by_assignee(
    assignee_id: int | None = None,
    assignee_name: str | None = None,
    db: Session = Depends(get_db),
):
    if assignee_id is None and not assignee_name:
        raise HTTPException(400, "Provide assignee_id or assignee_name")
    return sr.tasks_by_assignee(db, assignee_id, assignee_name)


@structured_router.get("/tasks-by-status")
def by_status(
    status: Literal["todo", "in_progress", "review", "completed"],
    db: Session = Depends(get_db),
):
    return sr.tasks_by_status(db, status)


@structured_router.get("/overdue-tasks")
def overdue(
    assignee_id: int | None = None,
    assignee_name: str | None = None,
    db: Session = Depends(get_db),
):
    return sr.overdue_tasks(db, assignee_id, assignee_name)


@structured_router.get("/project-progress/{project_id}")
def progress(project_id: int, db: Session = Depends(get_db)):
    result = sr.project_progress(db, project_id)
    if result is None:
        raise HTTPException(404, "Project not found")
    return result


@structured_router.get("/projects-by-name")
def projects_by_name(name: str, db: Session = Depends(get_db)):
    return sr.project_by_name(db, name)


@structured_router.get("/projects-without-tasks")
def no_tasks(db: Session = Depends(get_db)):
    return sr.projects_without_tasks(db)


@structured_router.get("/member-most-pending-tasks")
def top_member(db: Session = Depends(get_db)):
    return sr.member_with_most_pending_tasks(db)


@structured_router.get("/project-statistics")
def statistics(db: Session = Depends(get_db)):
    return sr.project_statistics(db)


@structured_router.get("/workload-summary")
def workload(db: Session = Depends(get_db)):
    return sr.workload_summary(db)


router.include_router(structured_router)
