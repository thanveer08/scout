"""
Pydantic schemas for the ranking / scoring system.
Validates user-submitted weights, filters, and shapes the response.
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional


class RankFilters(BaseModel):
    """
    Filters applied BEFORE scoring.
    Only players matching these criteria enter the ranking.
    """
    position_group: Optional[str] = Field(
        None,
        description="Position group: goalkeeper, defender, midfielder, forward"
    )
    min_age: Optional[int] = Field(None, ge=15, le=50)
    max_age: Optional[int] = Field(None, ge=15, le=50)
    min_minutes: Optional[int] = Field(None, ge=0, description="Minimum minutes played in the season")
    max_market_value: Optional[float] = Field(None, ge=0, description="Maximum market value in EUR")
    min_market_value: Optional[float] = Field(None, ge=0)
    league: Optional[str] = None
    season: Optional[str] = Field("2025-2026", description="Season to rank (default: 2025-2026)")
    competition: Optional[str] = None


class RankRequest(BaseModel):
    """
    A ranking request: which stats to weight, which filters to apply, how many results.

    Example:
    {
        "filters": {"position_group": "midfielder", "max_age": 25, "min_minutes": 900},
        "weights": {"passing": 0.4, "age": 0.3, "value": 0.3},
        "top": 10,
        "normalisation_method": "min_max"
    }
    """
    filters: RankFilters = Field(default_factory=RankFilters)
    weights: dict[str, float] = Field(
        ...,
        description="Stat name -> weight (0-1). Weights are normalised to sum to 1.0.",
        min_length=1,
    )
    top: int = Field(20, ge=1, le=200, description="Number of top players to return")
    normalisation_method: str = Field(
        "min_max",
        description="'min_max' or 'percentile'"
    )

    @field_validator("weights")
    @classmethod
    def weights_must_be_positive(cls, v: dict[str, float]) -> dict[str, float]:
        for stat_name, weight in v.items():
            if weight < 0:
                raise ValueError(f"Weight for '{stat_name}' must be non-negative, got {weight}")
        return v

    @field_validator("normalisation_method")
    @classmethod
    def valid_method(cls, v: str) -> str:
        allowed = {"min_max", "percentile"}
        if v not in allowed:
            raise ValueError(f"normalisation_method must be one of {allowed}")
        return v


class StatContribution(BaseModel):
    """How much one stat contributed to a player's total score."""
    stat_name: str
    raw_value: Optional[float] = None
    normalised_value: float
    weight: float
    weighted_score: float
    direction: str  # "higher_is_better" or "lower_is_better"


class PlayerScoreBreakdown(BaseModel):
    """Score breakdown for a single ranked player."""
    player_id: int
    name: str
    age: Optional[int] = None
    position: Optional[str] = None
    position_group: Optional[str] = None
    current_club_name: Optional[str] = None
    market_value_eur: Optional[float] = None
    image_url: Optional[str] = None
    total_score: float
    rank: int
    contributions: list[StatContribution]
    data_coverage: float = Field(
        description="Fraction of requested stats that had non-null data for this player (0-1)"
    )


class RankMetadata(BaseModel):
    """Metadata about the ranking computation."""
    total_eligible_players: int
    returned_count: int
    normalisation_method: str
    weights_normalised: dict[str, float]
    filters_applied: dict
    season: str


class RankResponse(BaseModel):
    """Complete ranking response with players and metadata."""
    players: list[PlayerScoreBreakdown]
    metadata: RankMetadata
