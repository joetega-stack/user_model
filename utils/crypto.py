from passlib.context import CryptContext
from fastapi import HTTPException,Depends
from fastapi.security import OAuth2PasswordBearer #allows us to pass our jwt to the server
from jose import jwt, JWTError, ExpiredSignatureError
from dotenv import load_dotenv
from os import getenv
from datetime import datetime,timedelta,timezone
from sqlalchemy.orm import Session
from db import get_db
from models.userModel import Base, User

load_dotenv()

secret = getenv("SECRET")
ALGORITHM = "HS256"
expires = 60


hash_context = CryptContext(schemes=["argon2"], deprecated="auto")
oauth = OAuth2PasswordBearer(tokenUrl="login")

def get_user_by_id(id: int, db:Session):
    try:
        found = db.query(User).get(id)
        return found
    except Exception as err:
        return err
    
    
    
def create_token(body: dict):
    if not secret:
        raise RuntimeError("SECRET is not set")
    encode = body.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=expires)
    encode.update({"exp": expire})
    
    return jwt.encode(encode,secret,algorithm=ALGORITHM)


def verify_token(token = Depends(oauth), db:Session = Depends(get_db)):
    try:
        value = jwt.decode(token, str(secret),algorithms=[ALGORITHM])
    except ExpiredSignatureError:
        raise HTTPException(400, detail="Token expired")
    except :
        raise HTTPException(401, detail="Invalid jwt")
    
    id = value['id']
    found = get_user_by_id(id,db)
    if not found or isinstance(found,Exception):
        raise HTTPException(status_code=400, detail="Invalid Token")
    if not value["token_version"] == found.token_version: 
        raise HTTPException(status_code=400, detail="expired Token")
    return found
    
def validate_admin(token = Depends(oauth), db: Session = Depends(get_db)):
    user = verify_token(token,db)  #takes the token and use it to verify the db
    return user.admin
    


def hash_password(password):
    hashed = hash_context.hash(password)
    return hashed


def verify(hashed, password):
    v = hash_context.verify(password, hashed)
    return v
