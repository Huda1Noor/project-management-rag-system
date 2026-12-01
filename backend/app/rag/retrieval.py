
from sqlalchemy import select, func

from app.models.project import Project, Task
from app.rag.search import semantic_search


def get_project_tasks(db, project_id):
    tasks = db.scalars(
        select(Task).where(Task.project_id == project_id)
    ).all()

    return [
        {
            "task_id": task.id,
            "title": task.title,
            "status": task.status,
            "priority": task.priority,
            "assignee": task.assignee.full_name if task.assignee else None,
            "due_date": str(task.due_date) if task.due_date else None
        }
        for task in tasks
    ]


def get_task_counts(db, project_id):
    results = db.execute(
        select(Task.status, func.count(Task.id))
        .where(Task.project_id == project_id)
        .group_by(Task.status)
    ).all()

    return {
        status: count
        for status, count in results
    }


def hybrid_retrieval(db, question, project_id):
    # Exact structured information from SQL
    project = db.get(Project, project_id)

    if not project:
        return {
            "error": "Project not found."
        }

    tasks = get_project_tasks(db, project_id)
    task_counts = get_task_counts(db, project_id)

    # Meaning-based information from vector search
    semantic_results = semantic_search(
        db=db,
        question=question,
        project_id=project_id,
        limit=5
    )

    return {
        "project": {
            "id": project.id,
            "name": project.name,
            "description": project.description,
            "status": project.status
        },
        "task_counts": task_counts,
        "tasks": tasks,
        "semantic_results": semantic_results
    }
