from datetime import datetime
from typing import Optional, Any, Literal
from pydantic import BaseModel, ConfigDict, Field


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=120)
    description: Optional[str] = Field(default=None, max_length=500)
    priority: Literal["low", "medium", "high"] = "medium"
    completed: bool = False


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=2, max_length=120)
    description: Optional[str] = Field(default=None, max_length=500)
    priority: Optional[Literal["low", "medium", "high"]] = None
    completed:Optional[bool] = None


class TaskResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id:int
    title:str
    description:Optional[str]
    priority:str
    completed:bool
    created_at:datetime
    updated_at:datetime


class TaskLogResponse(BaseModel):
    id:str
    task_id:int
    action:str
    details:dict[str,Any]
    timestamp:str



