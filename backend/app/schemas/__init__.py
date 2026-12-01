from datetime import date, datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, EmailStr, model_validator

ProjectStatus = Literal["planned", "active", "completed", "on_hold"]
TaskStatus = Literal["todo", "in_progress", "review", "completed"]
Priority = Literal["low", "medium", "high", "urgent"]

class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    description: str | None = None
    status: ProjectStatus = "planned"
    deadline: date | None = None

class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=160)
    description: str | None = None
    status: ProjectStatus | None = None
    deadline: date | None = None
    @model_validator(mode="after")
    def reject_null_required_fields(self):
        for field in ("name", "status"):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")
        return self

class ProjectOut(BaseModel):
    id: int; name: str; description: str | None; status: str; deadline: date | None
    progress: float; is_archived: bool; created_at: datetime; updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

class TaskCreate(BaseModel):
    project_id: int
    title: str = Field(min_length=1, max_length=180)
    description: str | None = None
    assignee_id: int | None = None
    priority: Priority = "medium"
    status: TaskStatus = "todo"
    due_date: date | None = None

class TaskUpdate(BaseModel):
    project_id: int | None = None
    title: str | None = Field(default=None, min_length=1, max_length=180)
    description: str | None = None
    assignee_id: int | None = None
    priority: Priority | None = None
    status: TaskStatus | None = None
    due_date: date | None = None
    @model_validator(mode="after")
    def reject_null_required_fields(self):
        for field in ("project_id", "title", "priority", "status"):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")
        return self

class TaskOut(BaseModel):
    id: int; project_id: int; title: str; description: str | None
    assignee_id: int | None; assignee_name: str | None = None
    priority: str; status: str; due_date: date | None; created_at: datetime; updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

class TeamMemberCreate(BaseModel):
    full_name: str = Field(min_length=1, max_length=120)
    email: str | None = None
    role: str = Field(default="member", max_length=80)

class TeamMemberUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=1, max_length=120)
    email: str | None = None
    role: str | None = Field(default=None, max_length=80)
    is_active: bool | None = None
    @model_validator(mode="after")
    def reject_null_required_fields(self):
        for field in ("full_name", "role", "is_active"):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")
        return self

class TeamMemberOut(BaseModel):
    id: int; full_name: str; email: str | None; role: str; is_active: bool; created_at: datetime
    model_config = ConfigDict(from_attributes=True)
