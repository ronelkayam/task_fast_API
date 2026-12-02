from datetime import datetime,timezone
from typing import Any,Optional

from fastapi import Depends, FastAPI, HTTPException,Query,status
from sqlalchemy.orm import Session

from app.database import Base,engine
from app.deps import get_db
from app.models import Task
from app.mongo import task_logs_collection
from schemas import TaskCreate,TaskUpdate,TaskResponse,TaskLogResponse

app = FastAPI(title="Task manager API")


@app.on_event("startup")
def on_startup()->None:
    Base.metadata.create_all(bind=engine)


def write_task_log(task_id:int,action:str,details:dict[str,Any]) -> None:
    task_logs_collection.insert_one(
        {
            "task_id": task_id,
            "action": action,
            "details": details,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    )


@app.post("/tasks", response_model=TaskResponse,status_code=status.HTTP_201_CREATED)
def create_task(payload:TaskCreate,db:Session = Depends(get_db))->Task:
    task=Task(
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
        completed=payload.completed,
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    write_task_log(
        task_id=task.id,
        action="CREATED",
        details={
            "title":task.title,
            "priority":task.priority,
            "completed":task.completed,
        },
    )
    return task



def list_tasks():
    pass


def get_task():
    pass

def update_task():
    pass

def delete_task():
    pass

def get_task_logs():
    pass

