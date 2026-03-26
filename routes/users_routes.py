from fastapi import APIRouter,Depends,HTTPException,status
from pydantic import BaseModel
from sqlalchemy.orm import Session,joinedload
from db import get_db
from models.userModel import User
from utils.crypto import verify_token,validate_admin
from routes.tasks_routes import TaskOut


router = APIRouter()


class UserItem(BaseModel):
    username: str
    password: str
    email: str
    
class signUpItem(BaseModel):
    name: str
    country: str
    username: str
    password: str
    email: str
    
class UpdateItem(BaseModel):
    username: str
    password: str
    email: str
    
class userResponse(BaseModel):
    id: int
    username:str
    email:str
    tasks: list[TaskOut] = []
    
    model_config = {"from_attributes": True}
    

    
@router.get("/users/", response_model=list[userResponse])
def get_users(db: Session=Depends(get_db), secure = Depends(verify_token), admin = Depends(validate_admin)):
    try:
        users = db.query(User).options(joinedload(User.tasks)).all()
        if not admin:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="unauthorized")
        return users
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(500, detail="Failed to get users")
    
    
    
@router.get("/user/{id}")
def get_user(id:int, db: Session=Depends(get_db), secure = Depends(verify_token), admin = Depends(validate_admin)):
    try:
        user = db.query(User).filter(User.id == id).first()
        if not user:
            raise HTTPException(status_code=404, detail="user not found")
        if not admin:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="unauthorized")
        return user
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=500, detail="Failed to get user")

@router.delete("/user/delete/{id}")
def delete_user(id: int, user: UserItem, db: Session=Depends(get_db), secure = Depends(verify_token), admin = Depends(validate_admin)):
    try:
        user = db.query(User).filter(User.id == id).first()
        if not user:
            raise HTTPException(status_code=404, detail="user not found")
        if not user.id == secure.id and not admin:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="unauthorized")
        db.delete(user)
        db.commit()
        return {"message": "user deleted"}
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Failed to get user")
    
    
@router.patch("/user/update/{id}")
def update_user(id:int, update: UpdateItem, db:Session=Depends(get_db), secure = Depends(verify_token)):
    try:
        user = db.query(User).filter(User.id == id).first()
        if not user:
            raise HTTPException(404, detail="user not found")
        if not user.id == secure.id:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="unauthorized")
        for key, value in update.model_dump(exclude_unset=True).items():
            setattr(user,key,value)
        db.commit()
        db.refresh(user)
        return user
    except Exception:
        raise HTTPException(status_code=500, detail="Failed to update user")
    
