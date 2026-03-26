from fastapi import APIRouter,Depends,HTTPException, Response
from pydantic import BaseModel
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session,joinedload
from typing import Optional,List
from db import get_db
from models.taskModel import Task
from utils.crypto import verify_token,validate_admin



router = APIRouter()


class TaskItem(BaseModel):
    title: str
    
class UpdateItem(BaseModel):
    title:Optional[str] = None
    completed:Optional[bool] = None
    
class TaskOut(BaseModel):
    id:int
    title:str
    completed:bool
    
    model_config = {"from_attributes": True}
    
    
@router.post("/tasks/add", response_model= TaskOut)
def add_task(task: TaskItem, response: Response, db:Session = Depends(get_db), secure = Depends(verify_token)):
    try:
        newTask = Task(
            title = task.title,
            user_id = secure.id
        )
        db.add(newTask)
        db.commit()
        db.refresh(newTask)
        response.status_code = 201
        return newTask
    except IntegrityError:
        db.rollback()
        raise HTTPException(500, detail="Failed to add product")
    
@router.get("/tasks", response_model=list[TaskOut])
def get_tasks(response:Response, db: Session=Depends(get_db), secure = Depends(verify_token), admin = Depends(validate_admin)):
    try:
        tasks = db.query(Task).all()
        if not admin:
            raise HTTPException(401,detail="unauthorized")
        response.status_code= 202
        return tasks
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(500, detail="Failed to get products")
    
    
@router.get("/task/{id}", response_model=TaskOut)
def get_task(id:int, response: Response, db: Session=Depends(get_db), secure = Depends(verify_token), admin = Depends(validate_admin)):
    try:
        task = db.query(Task).options(joinedload(Task.id)).filter(Task.id == id).first()
        if not task:
            raise HTTPException(status_code=404, detail="user not found")
        if not task.user_id == secure.id and not admin:
            raise HTTPException(402, detail="unauthotized")
        response.status_code= 202
        return task
    except Exception:
        raise
    except Exception as err:
        raise HTTPException(status_code=500, detail= err or "Failed to get product")
    
@router.delete("/tasks/delete/{id}")
def delete_task(id: int, response:Response, db: Session=Depends(get_db), secure = Depends(verify_token), admin = Depends(validate_admin)):
    try:
        task = db.query(Task).options(joinedload(Task.id)).filter(Task.id == id).first()
        if not task:
            raise HTTPException(status_code=404, detail="user not found")
        if not task.user_id == secure.id and not admin:
            raise HTTPException(402, detail="unauthotized")
        db.delete(task)
        db.commit()
        response.status_code=203
        return {"message": "task deleted"}
    except Exception:
        raise
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Failed to get product")
    
    
@router.patch("/tasks/update/{id}", response_model=TaskOut)
def update_task(id:int, update: UpdateItem, response:Response, db:Session=Depends(get_db), secure = Depends(verify_token)):
    try:
        task = db.query(Task).options(joinedload(Task.id)).filter(Task.id == id).first()
        if not task:
            raise HTTPException(404, detail="task not found")
        if not task.user_id == secure.id:
            raise HTTPException(402, detail="unauthorized")
        for key, value in update.model_dump(exclude_unset=True).items():
            setattr(task,key,value)
        db.commit()
        db.refresh(task)
        return task
    except Exception:
        raise
    except Exception as err:
        raise HTTPException(status_code=500, detail="Failed to update product")
    
