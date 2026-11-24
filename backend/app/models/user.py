"""
SQLAlchemy model for user accounts.
Handles registration and authentication.
"""

from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class User(Base):
    """
    Application user.
    Passwords are stored as bcrypt hashes — never plaintext.
    """
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    scouting_profiles = relationship(
        "ScoutingProfile", back_populates="owner", cascade="all, delete-orphan"
    )
    shortlists = relationship(
        "Shortlist", back_populates="owner", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<User(user_id={self.user_id}, email='{self.email}')>"
