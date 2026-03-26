from fastapi import APIRouter,Depends,HTTPException,status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from db import get_db
from models.userModel import User
from utils.crypto import hash_password
from utils.crypto import hash_password,verify,create_token


router = APIRouter()


class UserItem(BaseModel):
    password: str
    email: str
    
class signUpItem(BaseModel):
    name: str
    country: str
    username: str
    password: str
    email: str
    # admin: bool
    

class Found(BaseModel):
    token_version:int
    
    

@router.post("/auth/login", status_code=201)
def login(user: UserItem, db: Session=Depends(get_db)):
    try:
        found = db.query(User).filter(User.email == user.email).first()
        if not found:
            raise HTTPException(status_code=401, detail="invalid email or password")
        if not verify(found.password,user.password):
            raise HTTPException(status_code=401, detail="Invalid email or password")
        found.token_version += 1
        db.commit()
        token = create_token({"username":found.username, "name":found.name, "id": found.id, "token_version": found.token_version}) #to create the encryption
        return token
    except HTTPException:
        raise
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=500, detail="Database error during lohin")
    except Exception:
        raise HTTPException(status_code=500, detail="Failed to log in")
    
@router.post("/auth/signup", status_code=201)
def Signup(user: signUpItem, db: Session=Depends(get_db)):
    try:
        newLogin=User(
            name = user.name,
            country = user.country,
            username = user.username,
            password= hash_password(user.password),
            email = user.email,
            # admin = user.admin
        )
        db.add(newLogin)
        db.commit()
        db.refresh(newLogin)
        status.HTTP_201_CREATED
        return {"message":"user created"}
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Username or email already exist")
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Failed to add info")
    
    
