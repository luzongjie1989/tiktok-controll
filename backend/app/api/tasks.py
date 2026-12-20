import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.redis_client import queue_client
from app.models.task import Task
from app.schemas import TaskCreate, TaskOut
from app.services.task_dispatcher import dispatch_task_to_queue, ws_manager

router = APIRouter(prefix="/tasks", tags=["Redis 任务调度"])


@router.get("", response_model=list[TaskOut])
def list_tasks(limit: int = 50, db: Session = Depends(get_db)):
    return db.query(Task).order_by(Task.id.desc()).limit(limit).all()


@router.get("/queue/status")
def get_queue_status():
    return {
        "redis_connected": queue_client.is_redis_connected,
        "backend": "redis" if queue_client.is_redis_connected else "memory",
        "pending_jobs": queue_client.queue_length(),
    }


@router.post("", response_model=TaskOut)
async def create_and_dispatch_task(body: TaskCreate, db: Session = Depends(get_db)):
    task = Task(
        name=body.name,
        task_type=body.task_type,
        mode=body.mode,
        target_serials=json.dumps(body.target_serials, ensure_ascii=False),
        payload=json.dumps(body.payload, ensure_ascii=False),
        status="queued",
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    backend = dispatch_task_to_queue(
        task_id=task.id,
        task_type=body.task_type,
        mode=body.mode,
        serials=body.target_serials,
        payload=body.payload,
    )
    await ws_manager.broadcast(
        "task_queued",
        {"task_id": task.id, "name": task.name, "queue_backend": backend},
    )
    return task


@router.get("/{task_id}", response_model=TaskOut)
def get_task(task_id: int, db: Session = Depends(get_db)):
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task
