from datetime import datetime, timezone
from typing import Any, Optional

from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import Base, engine
from app.deps import get_db
from app.models import Task
from app.mongo import task_logs_collection
from app.schemas import TaskCreate, TaskUpdate, TaskResponse, TaskLogResponse

app = FastAPI(title="Task manager API")


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)


def write_task_log(task_id: int, action: str, details: dict[str, Any]) -> None:
    task_logs_collection.insert_one(
        {
            "task_id": task_id,
            "action": action,
            "details": details,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    )


@app.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate, db: Session = Depends(get_db)) -> Task:
    task = Task(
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
            "title": task.title,
            "priority": task.priority,
            "completed": task.completed,
        },
    )
    return task


@app.get("/tasks", response_model=list[TaskResponse])
def list_tasks(
        completed: Optional[bool] = Query(default=None),
        priority: Optional[str] = Query(default=None, pattern="^(low|medium|high)$"),
        db: Session = Depends(get_db)
) -> list[Task]:
    query = db.query(Task)
    if completed is not None:
        query = query.filter(Task.completed == completed)
    if priority is not None:
        query = query.filter(Task.priority == priority)
    return query.order_by(Task.id.desc()).all()


@app.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task(task_id: int, db:Session=Depends(get_db)) -> Task:
    task = db.query(Task).filter(Task.id == task_id).first()
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task

@app.put("/tasks/{task_id}", response_model=TaskResponse)
def update_task(
        task_id: int,
        payload: TaskUpdate,
        db: Session=Depends(get_db),
)->Task:
    task = db.query(Task).filter(Task.id == task_id).first()
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    update_data = payload.model_dump(exclude_unset=True)
    for field,value in update_data.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)

    write_task_log(
        task_id=task.id,
        action="UPDATED",
        details={"update_fields": update_data},
    )
    return task

@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id:int, db:Session=Depends(get_db)) -> None:
    task = db.query(Task).filter(Task.id == task_id).first()
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    delete_title = task.title
    db.delete(task)
    db.commit()


    write_task_log(
        task_id=task.id,
        action="DELETED",
        details={"title": delete_title},
    )

@app.get("/logs", response_model=list[TaskLogResponse])
def get_task_logs(task_id:Optional[int]=Query(default=None)) -> list[TaskLogResponse]:
    mongo_filter:dict[str, Any] = {}
    if task_id is not None:
        mongo_filter["task_id"] = task_id

    docs = list(task_logs_collection.find(mongo_filter).sort("_id",-1))
    return [
        TaskLogResponse(
            id=str(doc["_id"]),
            task_id=doc["task_id"],
            action=doc["action"],
            details=doc.get("details", {}),
            timestamp=doc["timestamp"],

        )
        for doc in docs
    ]
