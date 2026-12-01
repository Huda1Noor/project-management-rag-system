
from datetime import datetime, timezone

from sqlalchemy import BigInteger, String, Text, DateTime, select
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from pgvector.sqlalchemy import Vector

from app.database import Base


class SemanticEmbedding(Base):
    __tablename__ = "semantic_embeddings"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)

    record_type: Mapped[str] = mapped_column(String(30), nullable=False)
    record_id: Mapped[int] = mapped_column(BigInteger, nullable=False)

    project_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    task_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)

    content: Mapped[str] = mapped_column(Text, nullable=False)

    record_metadata: Mapped[dict] = mapped_column(
        "metadata", JSONB, default=dict
    )

    embedding: Mapped[list] = mapped_column(Vector(1024))

    source_updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    indexed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )


def store_embedding(
    db,
    record_type,
    record_id,
    content,
    embedding,
    project_id=None,
    task_id=None,
    metadata=None,
    source_updated_at=None
):
    record = db.scalar(
        select(SemanticEmbedding).where(
            SemanticEmbedding.record_type == record_type,
            SemanticEmbedding.record_id == record_id
        )
    )

    if record is None:
        record = SemanticEmbedding(
            record_type=record_type,
            record_id=record_id
        )
        db.add(record)

    record.content = content
    record.embedding = embedding
    record.project_id = project_id
    record.task_id = task_id
    record.record_metadata = metadata or {}
    record.source_updated_at = source_updated_at
    record.indexed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(record)

    return record



def search_similar(
    db,
    query_embedding,
    limit=5,
    record_type=None,
    project_id=None,
    task_id=None
):
    distance = SemanticEmbedding.embedding.cosine_distance(
        query_embedding
    )

    statement = select(
        SemanticEmbedding,
        distance.label("distance")
    )

    # Filter by record type: project, task, comment, activity
    if record_type:
        statement = statement.where(
            SemanticEmbedding.record_type == record_type
        )

    # Restrict search to a specific project
    if project_id is not None:
        statement = statement.where(
            SemanticEmbedding.project_id == project_id
        )

    # Restrict search to a specific task
    if task_id is not None:
        statement = statement.where(
            SemanticEmbedding.task_id == task_id
        )

    statement = statement.order_by(distance).limit(limit)

    results = db.execute(statement).all()

    matches = []

    for record, score in results:
        matches.append({
            "record_type": record.record_type,
            "record_id": record.record_id,
            "project_id": record.project_id,
            "task_id": record.task_id,
            "content": record.content,
            "metadata": record.record_metadata,
            "similarity": round(1 - score, 4)
        })

    return matches



def delete_embedding(db, record_type, record_id):
    record = db.scalar(
        select(SemanticEmbedding).where(
            SemanticEmbedding.record_type == record_type,
            SemanticEmbedding.record_id == record_id
        )
    )

    if record:
        db.delete(record)
        db.commit()
        return True

    return False
