"""Add comments, activities and pgvector semantic_embeddings tables (Huda's RAG module)."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB
from pgvector.sqlalchemy import Vector

revision = "0002_huda_comments_activity_rag"
down_revision = "0001_amna_project_task_schema"
branch_labels = None
depends_on = None


def _existing():
    return set(sa.inspect(op.get_bind()).get_table_names())


def upgrade():
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    have = _existing()
    if "comments" not in have:
        op.create_table(
            "comments",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("task_id", sa.Integer(), sa.ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False),
            sa.Column("user_id", sa.Integer(), nullable=False),
            sa.Column("user_name", sa.String(120), nullable=False),
            sa.Column("content", sa.Text(), nullable=False),
            sa.Column("created_at", sa.DateTime()),
        )
        op.create_index("ix_comments_id", "comments", ["id"])
        op.create_index("ix_comments_task_id", "comments", ["task_id"])
    if "activities" not in have:
        op.create_table(
            "activities",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("user_id", sa.Integer(), nullable=False),
            sa.Column("user_name", sa.String(120), nullable=False),
            sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="SET NULL")),
            sa.Column("task_id", sa.Integer(), sa.ForeignKey("tasks.id", ondelete="SET NULL")),
            sa.Column("action", sa.String(100), nullable=False),
            sa.Column("description", sa.Text(), nullable=False),
            sa.Column("created_at", sa.DateTime()),
        )
        op.create_index("ix_activities_id", "activities", ["id"])
        op.create_index("ix_activities_created_at", "activities", ["created_at"])
    if "semantic_embeddings" not in have:
        op.create_table(
            "semantic_embeddings",
            sa.Column("id", sa.BigInteger(), primary_key=True),
            sa.Column("record_type", sa.String(30), nullable=False),
            sa.Column("record_id", sa.BigInteger(), nullable=False),
            sa.Column("project_id", sa.BigInteger()),
            sa.Column("task_id", sa.BigInteger()),
            sa.Column("content", sa.Text(), nullable=False),
            sa.Column("metadata", JSONB()),
            sa.Column("embedding", Vector(1024)),
            sa.Column("source_updated_at", sa.DateTime(timezone=True)),
            sa.Column("indexed_at", sa.DateTime(timezone=True)),
        )


def downgrade():
    op.drop_table("semantic_embeddings")
    op.drop_table("activities")
    op.drop_table("comments")
