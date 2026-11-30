"""Create Amna project, task and team-member tables."""
from alembic import op
import sqlalchemy as sa
revision="0001_amna_project_task_schema"
down_revision=None
branch_labels=None
depends_on=None
def upgrade():
    op.create_table("team_members",sa.Column("id",sa.Integer(),primary_key=True),sa.Column("full_name",sa.String(120),nullable=False),sa.Column("email",sa.String(255),nullable=True),sa.Column("role",sa.String(80),nullable=False,server_default="member"),sa.Column("is_active",sa.Boolean(),nullable=False,server_default=sa.true()),sa.Column("created_at",sa.DateTime(),nullable=False))
    op.create_index("ix_team_members_full_name","team_members",["full_name"])
    op.create_index("ix_team_members_email","team_members",["email"],unique=True)
    op.create_table("projects",sa.Column("id",sa.Integer(),primary_key=True),sa.Column("name",sa.String(160),nullable=False),sa.Column("description",sa.Text()),sa.Column("status",sa.String(30),nullable=False,server_default="planned"),sa.Column("deadline",sa.Date()),sa.Column("progress",sa.Float(),nullable=False,server_default="0"),sa.Column("is_archived",sa.Boolean(),nullable=False,server_default=sa.false()),sa.Column("created_at",sa.DateTime(),nullable=False),sa.Column("updated_at",sa.DateTime(),nullable=False),sa.CheckConstraint("progress >= 0 AND progress <= 100",name="ck_project_progress_range"))
    op.create_index("ix_projects_name","projects",["name"]); op.create_index("ix_projects_status","projects",["status"]); op.create_index("ix_projects_is_archived","projects",["is_archived"])
    op.create_table("tasks",sa.Column("id",sa.Integer(),primary_key=True),sa.Column("project_id",sa.Integer(),sa.ForeignKey("projects.id",ondelete="CASCADE"),nullable=False),sa.Column("assignee_id",sa.Integer(),sa.ForeignKey("team_members.id",ondelete="SET NULL")),sa.Column("title",sa.String(180),nullable=False),sa.Column("description",sa.Text()),sa.Column("priority",sa.String(20),nullable=False,server_default="medium"),sa.Column("status",sa.String(30),nullable=False,server_default="todo"),sa.Column("due_date",sa.Date()),sa.Column("created_at",sa.DateTime(),nullable=False),sa.Column("updated_at",sa.DateTime(),nullable=False))
    for col in ("project_id","assignee_id","title","priority","status","due_date"):
        op.create_index(f"ix_tasks_{col}","tasks",[col])
def downgrade():
    op.drop_table("tasks"); op.drop_table("projects"); op.drop_table("team_members")
