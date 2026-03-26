from db import Base
from sqlalchemy import Column,Integer,String
from sqlalchemy.orm import Mapped,mapped_column,relationship


class User(Base):
    __tablename__ = 'users'
    
    id=Column(Integer, primary_key=True, index=True)
    username=Column(String,nullable=False,unique=True)
    password=Column(String,nullable=False)
    email=Column(String,nullable=False,unique=True)
    name=Column(String,nullable=False)
    country=Column(String,nullable=False)
    admin: Mapped[str] = mapped_column(nullable=True,default=None)
    token_version: Mapped[int]=mapped_column(default=0)
    tasks = relationship("Task",back_populates="user",cascade="all, delete-orphan")