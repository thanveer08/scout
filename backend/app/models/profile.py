"""
SQLAlchemy models for scouting profiles and shortlists.
A scouting profile stores a user's custom formula (weights + filters).
A shortlist stores bookmarked players.
"""

from sqlalchemy import (
    Column, Integer, String, Text, DateTime, ForeignKey, Index
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class ScoutingProfile(Base):
    """
    A saved scouting formula: named weights and filters that can be re-run.
    Example name: "Cheap Young Playmaker"
    weights_json: '{"passing": 0.4, "age": 0.3, "value": 0.3}'
    filters_json: '{"position_group": "midfielder", "max_age": 25, "min_minutes": 900}'
    """
    __tablename__ = "scouting_profiles"

    profile_id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False, index=True)
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    weights_json = Column(Text, nullable=False)    # JSON string of stat weights
    filters_json = Column(Text, nullable=False)    # JSON string of filter criteria
    normalisation_method = Column(String(20), default="min_max")  # "min_max" or "percentile"
    top_n = Column(Integer, default=20)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    owner = relationship("User", back_populates="scouting_profiles")

    __table_args__ = (
        Index("ix_sp_user_name", "user_id", "name"),
    )

    def __repr__(self):
        return f"<ScoutingProfile(profile_id={self.profile_id}, name='{self.name}')>"


class Shortlist(Base):
    """
    A user's bookmarked player with an optional note.
    """
    __tablename__ = "shortlists"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False, index=True)
    player_id = Column(Integer, ForeignKey("players.player_id"), nullable=False, index=True)
    note = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    owner = relationship("User", back_populates="shortlists")
    player = relationship("Player")

    __table_args__ = (
        Index("ix_shortlist_user_player", "user_id", "player_id", unique=True),
    )

    def __repr__(self):
        return f"<Shortlist(user_id={self.user_id}, player_id={self.player_id})>"
