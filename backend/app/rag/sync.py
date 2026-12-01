
from app.models.project import Project, Task
from app.models.comment import Comment
from app.models.activity import Activity

from app.rag.embeddings import generate_embedding
from app.rag.vectorstore import store_embedding, delete_embedding


def sync_record(db, record_type, record_id):

    # Fetch the original database record
    if record_type == "project":
        record = db.get(Project, record_id)

        if not record:
            return False

        content = (
            f"Project: {record.name}. "
            f"Description: {record.description or 'No description'}. "
            f"Status: {record.status}."
        )

        project_id = record.id
        task_id = None

        metadata = {
            "project_name": record.name,
            "status": record.status
        }

        source_updated_at = record.created_at

    elif record_type == "task":
        record = db.get(Task, record_id)

        if not record:
            return False

        content = (
            f"Task: {record.title}. "
            f"Description: {record.description or 'No description'}. "
            f"Priority: {record.priority}. "
            f"Status: {record.status}. "
            f"Assignee: {record.assignee.full_name if record.assignee else 'Unassigned'}."
        )

        project_id = record.project_id
        task_id = record.id

        metadata = {
            "task_title": record.title,
            "assignee_name": record.assignee.full_name if record.assignee else None,
            "priority": record.priority,
            "status": record.status
        }

        source_updated_at = record.created_at

    elif record_type == "comment":
        record = db.get(Comment, record_id)

        if not record:
            return False

        task = db.get(Task, record.task_id)

        if not task:
            return False

        content = (
            f"Comment by {record.user_name} "
            f"on task {task.title}: {record.content}"
        )

        project_id = task.project_id
        task_id = task.id

        metadata = {
            "user_id": record.user_id,
            "user_name": record.user_name,
            "task_title": task.title
        }

        source_updated_at = record.created_at

    elif record_type == "activity":
        record = db.get(Activity, record_id)

        if not record:
            return False

        task = None

        if record.task_id:
            task = db.get(Task, record.task_id)

        project_id = record.project_id

        if project_id is None and task:
            project_id = task.project_id

        content = (
            f"Activity: {record.action}. "
            f"Description: {record.description}. "
            f"Performed by: {record.user_name}."
        )

        task_id = record.task_id

        metadata = {
            "user_id": record.user_id,
            "user_name": record.user_name,
            "action": record.action
        }

        source_updated_at = record.created_at

    else:
        raise ValueError("Invalid record type")

    # Generate a new embedding
    embedding = generate_embedding(content)

    # Store or update the existing embedding
    store_embedding(
        db=db,
        record_type=record_type,
        record_id=record.id,
        content=content,
        embedding=embedding,
        project_id=project_id,
        task_id=task_id,
        metadata=metadata,
        source_updated_at=source_updated_at
    )

    return True


def remove_record_embedding(db, record_type, record_id):

    return delete_embedding(
        db=db,
        record_type=record_type,
        record_id=record_id
    )
