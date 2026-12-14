"""
Pydantic schemas for scouting profiles and shortlists.
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


# ---------- Scouting Profiles ----------

class ProfileCreate(BaseModel):
    """Create a new scouting profile."""
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    weights: dict[str, float] = Field(..., min_length=1)
    filters: dict = Field(default_factory=dict)
    normalisation_method: str = Field("min_max")
    top_n: int = Field(20, ge=1, le=200)


class ProfileUpdate(BaseModel):
    """Update an existing profile (all fields optional)."""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    weights: Optional[dict[str, float]] = None
    filters: Optional[dict] = None
    normalisation_method: Optional[str] = None
    top_n: Optional[int] = Field(None, ge=1, le=200)


class ProfileResponse(BaseModel):
    """Scouting profile response."""
    profile_id: int
    user_id: int
    name: str
    description: Optional[str] = None
    weights: dict[str, float]
    filters: dict
    normalisation_method: str
    top_n: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ---------- Shortlists ----------

class ShortlistCreate(BaseModel):
    """Add a player to the shortlist."""
    player_id: int
    note: Optional[str] = None


class ShortlistResponse(BaseModel):
    """Shortlisted player."""
    id: int
    user_id: int
    player_id: int
    player_name: Optional[str] = None
    player_position: Optional[str] = None
    player_club: Optional[str] = None
    image_url: Optional[str] = None
    note: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
