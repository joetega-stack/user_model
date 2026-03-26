from db import Base
from sqlalchemy import Column,Integer,String,Boolean,ForeignKey
from sqlalchemy.orm import relationship,Mapped,mapped_column


class Task(Base):
    __tablename__ = 'tasks'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[int] = mapped_column(String,nullable=False)
    completed: Mapped[int] = mapped_column(Boolean, default=False)
    user_id : Mapped[int] = mapped_column(Integer,ForeignKey("users.id"),nullable=False)
    user = relationship("User",back_populates="tasks")