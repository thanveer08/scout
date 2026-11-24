"""
Pydantic schemas for player data — request/response validation.
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import date


class PlayerBase(BaseModel):
    """Minimal player info for list views."""
    player_id: int
    name: str
    age: Optional[int] = None
    nationality: Optional[str] = None
    position: Optional[str] = None
    position_group: Optional[str] = None
    current_club_name: Optional[str] = None
    market_value_eur: Optional[float] = None
    image_url: Optional[str] = None

    class Config:
        from_attributes = True


class SeasonStatsResponse(BaseModel):
    """Season stats for a player in a single competition."""
    season: str
    competition: Optional[str] = None
    minutes_played: int = 0
    appearances: int = 0
    goals: int = 0
    assists: int = 0
    goals_per_90: float = 0.0
    assists_per_90: float = 0.0
    xg: Optional[float] = None
    xa: Optional[float] = None
    xg_per_90: Optional[float] = None
    xa_per_90: Optional[float] = None
    passes_completed_pct: Optional[float] = None
    key_passes: int = 0
    key_passes_per_90: float = 0.0
    progressive_passes: int = 0
    progressive_passes_per_90: float = 0.0
    progressive_carries: int = 0
    progressive_carries_per_90: float = 0.0
    tackles: int = 0
    tackles_per_90: float = 0.0
    interceptions: int = 0
    interceptions_per_90: float = 0.0
    aerial_duels_won_pct: Optional[float] = None
    dribbles_completed: int = 0
    dribbles_completed_pct: Optional[float] = None
    shots_on_target_pct: Optional[float] = None
    yellow_cards: int = 0
    red_cards: int = 0

    class Config:
        from_attributes = True


class PlayerResponse(PlayerBase):
    """Player with current market value."""
    pass


class PlayerDetailResponse(PlayerBase):
    """Full player detail including all season stats and valuation history."""
    date_of_birth: Optional[date] = None
    height_cm: Optional[int] = None
    foot: Optional[str] = None
    league: Optional[str] = None
    season_stats: list[SeasonStatsResponse] = []
    valuation_history: list[dict] = []

    class Config:
        from_attributes = True


class PlayerSearchParams(BaseModel):
    """Query parameters for player search."""
    name: Optional[str] = Field(None, description="Search by player name (partial match)")
    position_group: Optional[str] = Field(None, description="Filter: goalkeeper, defender, midfielder, forward")
    league: Optional[str] = Field(None, description="Filter by league name")
    nationality: Optional[str] = Field(None, description="Filter by nationality")
    min_age: Optional[int] = Field(None, ge=15, le=50)
    max_age: Optional[int] = Field(None, ge=15, le=50)
    min_market_value: Optional[float] = Field(None, ge=0)
    max_market_value: Optional[float] = Field(None, ge=0)
    page: int = Field(1, ge=1)
    per_page: int = Field(20, ge=1, le=100)


class PlayerListResponse(BaseModel):
    """Paginated list of players."""
    players: list[PlayerResponse]
    total: int
    page: int
    per_page: int
    total_pages: int
