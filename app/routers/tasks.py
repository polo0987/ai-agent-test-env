import math
from datetime import datetime
from fastapi import APIRouter, Request, Depends, Form, Query, Body
from fastapi.responses import RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.database import get_db
from app.models import Task, TaskStatus, TaskPriority

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

PAGE_SIZE = 10


def get_current_user(request: Request):
    user_id = request.cookies.get("user_id")
    username = request.cookies.get("username")
    if not user_id:
        return None
    return {"id": int(user_id), "username": username}


def require_login(request: Request):
    user = get_current_user(request)
    if not user:
        return None
    return user


# ========== API Endpoints ==========

@router.get("/api/tasks")
def api_task_list(
    search: str = Query("", alias="search"),
    status: str = Query("", alias="status"),
    page: int = Query(1, ge=1),
    db: Session = Depends(get_db)
):
    query = db.query(Task)
    if search:
        query = query.filter(
            or_(
                Task.name.contains(search),
                Task.description.contains(search)
            )
        )
    if status:
        query = query.filter(Task.status == status)

    total = query.count()
    total_pages = max(1, math.ceil(total / PAGE_SIZE))
    tasks = query.order_by(Task.created_at.desc()).offset(
        (page - 1) * PAGE_SIZE
    ).limit(PAGE_SIZE).all()

    return {
        "tasks": [
            {
                "id": t.id,
                "name": t.name,
                "description": t.description,
                "status": t.status,
                "priority": t.priority,
                "due_date": t.due_date,
                "created_at": t.created_at.isoformat() if t.created_at else None,
                "updated_at": t.updated_at.isoformat() if t.updated_at else None,
            }
            for t in tasks
        ],
        "total": total,
        "page": page,
        "total_pages": total_pages,
    }


@router.get("/api/tasks/{task_id}")
def api_task_detail(task_id: int, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        return JSONResponse(status_code=404, content={"detail": "Task not found"})
    return {
        "id": task.id,
        "name": task.name,
        "description": task.description,
        "status": task.status,
        "priority": task.priority,
        "due_date": task.due_date,
        "created_at": task.created_at.isoformat() if task.created_at else None,
        "updated_at": task.updated_at.isoformat() if task.updated_at else None,
    }


@router.post("/api/tasks")
def api_create_task(
    name: str = Form(...),
    description: str = Form(""),
    priority: str = Form(TaskPriority.MEDIUM.value),
    due_date: str = Form(""),
    db: Session = Depends(get_db)
):
    task = Task(
        name=name,
        description=description,
        priority=priority,
        due_date=due_date if due_date else None,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return {"id": task.id, "message": "Task created successfully"}


@router.put("/api/tasks/{task_id}")
def api_update_task(
    task_id: int,
    name: str = Form(...),
    description: str = Form(""),
    status: str = Form(TaskStatus.TODO.value),
    priority: str = Form(TaskPriority.MEDIUM.value),
    due_date: str = Form(""),
    db: Session = Depends(get_db)
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        return JSONResponse(status_code=404, content={"detail": "Task not found"})
    task.name = name
    task.description = description
    task.status = status
    task.priority = priority
    task.due_date = due_date if due_date else None
    task.updated_at = datetime.utcnow()
    db.commit()
    return {"message": "Task updated successfully"}


@router.delete("/api/tasks/{task_id}")
def api_delete_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        return JSONResponse(status_code=404, content={"detail": "Task not found"})
    db.delete(task)
    db.commit()
    return {"message": "Task deleted successfully"}


@router.post("/api/tasks/batch-delete")
def api_batch_delete_tasks(
    task_ids: list[int] = Body(..., embed=True),
    db: Session = Depends(get_db)
):
    if not task_ids:
        return JSONResponse(
            status_code=400,
            content={"detail": "Task IDs list cannot be empty"}
        )

    deleted_count = 0
    not_found_ids = []
    for task_id in task_ids:
        task = db.query(Task).filter(Task.id == task_id).first()
        if task:
            db.delete(task)
            deleted_count += 1
        else:
            not_found_ids.append(task_id)

    db.commit()
    result = {
        "message": f"Successfully deleted {deleted_count} task(s)",
        "deleted_count": deleted_count,
    }
    if not_found_ids:
        result["not_found_ids"] = not_found_ids
    return result


# ========== Page Endpoints ==========

@router.get("/tasks")
def task_list_page(
    request: Request,
    search: str = Query("", alias="search"),
    status: str = Query("", alias="status"),
    page: int = Query(1, ge=1),
    db: Session = Depends(get_db)
):
    user = require_login(request)
    if not user:
        return RedirectResponse(url="/login", status_code=302)

    query = db.query(Task)
    if search:
        query = query.filter(
            or_(
                Task.name.contains(search),
                Task.description.contains(search)
            )
        )
    if status:
        query = query.filter(Task.status == status)

    total = query.count()
    total_pages = max(1, math.ceil(total / PAGE_SIZE))
    tasks = query.order_by(Task.created_at.desc()).offset(
        (page - 1) * PAGE_SIZE
    ).limit(PAGE_SIZE).all()

    return templates.TemplateResponse("task_list.html", {
        "request": request,
        "user": user,
        "tasks": tasks,
        "search": search,
        "status_filter": status,
        "page": page,
        "total_pages": total_pages,
        "total": total,
        "statuses": [s.value for s in TaskStatus],
    })


@router.get("/tasks/create")
def task_create_page(request: Request):
    user = require_login(request)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    return templates.TemplateResponse("task_create.html", {
        "request": request,
        "user": user,
        "priorities": [p.value for p in TaskPriority],
        "errors": {},
    })


@router.post("/tasks/create")
def task_create(
    request: Request,
    name: str = Form(""),
    description: str = Form(""),
    priority: str = Form(TaskPriority.MEDIUM.value),
    due_date: str = Form(""),
    db: Session = Depends(get_db)
):
    user = require_login(request)
    if not user:
        return RedirectResponse(url="/login", status_code=302)

    errors = {}
    if not name.strip():
        errors["name"] = "Task name is required"
    if name and len(name) > 200:
        errors["name"] = "Task name must be 200 characters or less"

    if errors:
        return templates.TemplateResponse("task_create.html", {
            "request": request,
            "user": user,
            "priorities": [p.value for p in TaskPriority],
            "errors": errors,
            "form_data": {
                "name": name,
                "description": description,
                "priority": priority,
                "due_date": due_date,
            }
        })

    task = Task(
        name=name.strip(),
        description=description.strip(),
        priority=priority,
        due_date=due_date if due_date else None,
    )
    db.add(task)
    db.commit()
    return RedirectResponse(url="/tasks", status_code=302)


@router.get("/tasks/{task_id}")
def task_detail_page(request: Request, task_id: int, db: Session = Depends(get_db)):
    user = require_login(request)
    if not user:
        return RedirectResponse(url="/login", status_code=302)

    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        return RedirectResponse(url="/tasks", status_code=302)

    return templates.TemplateResponse("task_detail.html", {
        "request": request,
        "user": user,
        "task": task,
    })


@router.get("/tasks/{task_id}/edit")
def task_edit_page(request: Request, task_id: int, db: Session = Depends(get_db)):
    user = require_login(request)
    if not user:
        return RedirectResponse(url="/login", status_code=302)

    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        return RedirectResponse(url="/tasks", status_code=302)

    return templates.TemplateResponse("task_edit.html", {
        "request": request,
        "user": user,
        "task": task,
        "statuses": [s.value for s in TaskStatus],
        "priorities": [p.value for p in TaskPriority],
        "errors": {},
    })


@router.post("/tasks/{task_id}/edit")
def task_update(
    request: Request,
    task_id: int,
    name: str = Form(""),
    description: str = Form(""),
    status: str = Form(TaskStatus.TODO.value),
    priority: str = Form(TaskPriority.MEDIUM.value),
    due_date: str = Form(""),
    db: Session = Depends(get_db)
):
    user = require_login(request)
    if not user:
        return RedirectResponse(url="/login", status_code=302)

    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        return RedirectResponse(url="/tasks", status_code=302)

    errors = {}
    if not name.strip():
        errors["name"] = "Task name is required"
    if name and len(name) > 200:
        errors["name"] = "Task name must be 200 characters or less"

    if errors:
        return templates.TemplateResponse("task_edit.html", {
            "request": request,
            "user": user,
            "task": task,
            "statuses": [s.value for s in TaskStatus],
            "priorities": [p.value for p in TaskPriority],
            "errors": errors,
        })

    task.name = name.strip()
    task.description = description.strip()
    task.status = status
    task.priority = priority
    task.due_date = due_date if due_date else None
    task.updated_at = datetime.utcnow()
    db.commit()
    return RedirectResponse(url=f"/tasks/{task_id}", status_code=302)


@router.post("/tasks/{task_id}/delete")
def task_delete(
    request: Request,
    task_id: int,
    confirm_name: str = Form(""),
    db: Session = Depends(get_db)
):
    user = require_login(request)
    if not user:
        return RedirectResponse(url="/login", status_code=302)

    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        return RedirectResponse(url="/tasks", status_code=302)

    if confirm_name.strip() != task.name:
        return templates.TemplateResponse("task_detail.html", {
            "request": request,
            "user": user,
            "task": task,
            "delete_error": "Task name does not match. Please type the exact task name to confirm deletion.",
        })

    db.delete(task)
    db.commit()
    return RedirectResponse(url="/tasks", status_code=302)
