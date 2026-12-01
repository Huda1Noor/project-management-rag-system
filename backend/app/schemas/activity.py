
from datetime import datetime
from pydantic import BaseModel, ConfigDict


class ActivityCreate(BaseModel):
    user_id: int
    user_name: str
    project_id: int | None = None
    task_id: int | None = None
    action: str
    description: str


class ActivityResponse(BaseModel):
    id: int
    user_id: int
    user_name: str
    project_id: int | None
    task_id: int | None
    action: str
    description: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
