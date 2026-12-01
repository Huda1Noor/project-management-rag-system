
from app.models.project import Project, Task
from app.models.comment import Comment
from app.models.activity import Activity

from app.rag.embeddings import generate_embedding
from app.rag.vectorstore import store_embedding


def index_projects(db):
    projects = db.query(Project).all()
    count = 0

    for project in projects:
        content = (
            f"Project: {project.name}. "
            f"Description: {project.description or 'No description'}. "
            f"Status: {project.status}."
        )

        embedding = generate_embedding(content)

        store_embedding(
            db=db,
            record_type="project",
            record_id=project.id,
            content=content,
            embedding=embedding,
            project_id=project.id,
            metadata={
                "project_name": project.name,
                "status": project.status
            },
            source_updated_at=project.created_at
        )

        count += 1

    return count


def index_tasks(db):
    tasks = db.query(Task).all()
    count = 0

    for task in tasks:
        content = (
            f"Task: {task.title}. "
            f"Description: {task.description or 'No description'}. "
            f"Priority: {task.priority}. "
            f"Status: {task.status}. "
            f"Assignee: {task.assignee_name or 'Unassigned'}."
        )

        embedding = generate_embedding(content)

        store_embedding(
            db=db,
            record_type="task",
            record_id=task.id,
            content=content,
            embedding=embedding,
            project_id=task.project_id,
            task_id=task.id,
            metadata={
                "task_title": task.title,
                "assignee_name": task.assignee.full_name if task.assignee else None,
                "priority": task.priority,
                "status": task.status
            },
            source_updated_at=task.created_at
        )

        count += 1

    return count


def index_comments(db):
    comments = db.query(Comment).all()
    count = 0

    for comment in comments:
        task = db.get(Task, comment.task_id)

        if task is None:
            continue

        content = (
            f"Comment by {comment.user_name} "
            f"on task {task.title}: {comment.content}"
        )

        embedding = generate_embedding(content)

        store_embedding(
            db=db,
            record_type="comment",
            record_id=comment.id,
            content=content,
            embedding=embedding,
            project_id=task.project_id,
            task_id=comment.task_id,
            metadata={
                "user_id": comment.user_id,
                "user_name": comment.user_name,
                "task_title": task.title
            },
            source_updated_at=comment.created_at
        )

        count += 1

    return count


def index_activities(db):
    activities = db.query(Activity).all()
    count = 0

    for activity in activities:
        task = None

        if activity.task_id:
            task = db.get(Task, activity.task_id)

        project_id = activity.project_id

        if project_id is None and task:
            project_id = task.project_id

        content = (
            f"Activity: {activity.action}. "
            f"Description: {activity.description}. "
            f"Performed by: {activity.user_name}."
        )

        embedding = generate_embedding(content)

        store_embedding(
            db=db,
            record_type="activity",
            record_id=activity.id,
            content=content,
            embedding=embedding,
            project_id=project_id,
            task_id=activity.task_id,
            metadata={
                "user_id": activity.user_id,
                "user_name": activity.user_name,
                "action": activity.action
            },
            source_updated_at=activity.created_at
        )

        count += 1

    return count


def index_all_records(db):
    project_count = index_projects(db)
    task_count = index_tasks(db)
    comment_count = index_comments(db)
    activity_count = index_activities(db)

    return {
        "projects_indexed": project_count,
        "tasks_indexed": task_count,
        "comments_indexed": comment_count,
        "activities_indexed": activity_count,
        "total_indexed": (
            project_count
            + task_count
            + comment_count
            + activity_count
        )
    }
