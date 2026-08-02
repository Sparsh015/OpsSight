import string
from fastapi import status
from app.database import Base
from sqlalchemy import Column, ForeignKey, Integer, String, DateTime, Boolean, null
from datetime import datetime
from sqlalchemy.orm import relationship

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)

    username = Column(
        String(100),
        unique=True,
        nullable=False
    )

    email = Column(
        String(255),
        unique=True,
        nullable=False
    )

    password_hash = Column(
        String(255),
        nullable=False
    )

    role = Column(
        String(20),
        default="user",
        nullable=False
    )

    created_at = Column(
        DateTime,
        default=datetime.now,
        nullable=False
    )

    last_login = Column(
        DateTime,
        nullable=True
    )

    status_slug = Column(
        String(100),
        unique= True,
        nullable= False
    )

    public_status_enabled = Column(
        Boolean,
        default= False,
        nullable= False
    )

    monitors = relationship("Monitor", back_populates="user")