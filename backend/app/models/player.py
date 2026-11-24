"""
SQLAlchemy models for football player data.
Covers: Player identity, Club, Season Statistics, and Market Valuations.
"""

from sqlalchemy import (
    Column, Integer, String, Float, Date, ForeignKey, Index, UniqueConstraint
)
from sqlalchemy.orm import relationship
from app.database import Base


class Club(Base):
    """Football club entity."""
    __tablename__ = "clubs"

    club_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    league = Column(String(100), nullable=True)
    country = Column(String(100), nullable=True)

    # Relationships
    players = relationship("Player", back_populates="club")

    def __repr__(self):
        return f"<Club(club_id={self.club_id}, name='{self.name}')>"


class Player(Base):
    """
    Core player identity and profile.
    Position groups: goalkeeper, defender, midfielder, forward.
    """
    __tablename__ = "players"

    player_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False, index=True)
    date_of_birth = Column(Date, nullable=True)
    age = Column(Integer, nullable=True)
    nationality = Column(String(100), nullable=True)
    position = Column(String(50), nullable=True)          # e.g. "Central Midfielder"
    position_group = Column(String(30), nullable=True)    # e.g. "midfielder"
    height_cm = Column(Integer, nullable=True)
    foot = Column(String(10), nullable=True)              # "Left", "Right", "Both"
    current_club_id = Column(Integer, ForeignKey("clubs.club_id"), nullable=True)
    current_club_name = Column(String(200), nullable=True)
    image_url = Column(String(500), nullable=True)

    # Relationships
    club = relationship("Club", back_populates="players")
    season_stats = relationship("PlayerSeasonStats", back_populates="player", cascade="all, delete-orphan")
    valuations = relationship("PlayerValuation", back_populates="player", cascade="all, delete-orphan")

    # Indexes for common filter queries
    __table_args__ = (
        Index("ix_players_position_group", "position_group"),
        Index("ix_players_age", "age"),
        Index("ix_players_nationality", "nationality"),
    )

    def __repr__(self):
        return f"<Player(player_id={self.player_id}, name='{self.name}', position='{self.position}')>"


class PlayerSeasonStats(Base):
    """
    Season-level performance statistics for a player.
    All rate stats (per 90) are precomputed during ETL.
    """
    __tablename__ = "player_season_stats"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(Integer, ForeignKey("players.player_id"), nullable=False, index=True)
    season = Column(String(20), nullable=False)           # e.g. "2025-2026"
    competition = Column(String(100), nullable=True)      # e.g. "Premier League"
    
    # --- Playing Time ---
    minutes_played = Column(Integer, default=0)
    appearances = Column(Integer, default=0)
    
    # --- Goals & Assists ---
    goals = Column(Integer, default=0)
    assists = Column(Integer, default=0)
    goals_per_90 = Column(Float, default=0.0)
    assists_per_90 = Column(Float, default=0.0)
    
    # --- Expected Goals ---
    xg = Column(Float, nullable=True)
    xa = Column(Float, nullable=True)
    xg_per_90 = Column(Float, nullable=True)
    xa_per_90 = Column(Float, nullable=True)
    
    # --- Passing ---
    passes_completed = Column(Integer, default=0)
    passes_attempted = Column(Integer, default=0)
    passes_completed_pct = Column(Float, nullable=True)
    key_passes = Column(Integer, default=0)
    key_passes_per_90 = Column(Float, default=0.0)
    progressive_passes = Column(Integer, default=0)
    progressive_passes_per_90 = Column(Float, default=0.0)
    through_balls = Column(Integer, default=0)
    long_balls_completed_pct = Column(Float, nullable=True)
    crosses = Column(Integer, default=0)
    crosses_per_90 = Column(Float, default=0.0)
    
    # --- Carrying / Dribbling ---
    progressive_carries = Column(Integer, default=0)
    progressive_carries_per_90 = Column(Float, default=0.0)
    dribbles_completed = Column(Integer, default=0)
    dribbles_completed_pct = Column(Float, nullable=True)
    
    # --- Defending ---
    tackles = Column(Integer, default=0)
    tackles_per_90 = Column(Float, default=0.0)
    interceptions = Column(Integer, default=0)
    interceptions_per_90 = Column(Float, default=0.0)
    blocks = Column(Integer, default=0)
    clearances = Column(Integer, default=0)
    aerial_duels_won = Column(Integer, default=0)
    aerial_duels_won_pct = Column(Float, nullable=True)
    
    # --- Shooting ---
    shots = Column(Integer, default=0)
    shots_on_target = Column(Integer, default=0)
    shots_on_target_pct = Column(Float, nullable=True)
    
    # --- Discipline ---
    yellow_cards = Column(Integer, default=0)
    red_cards = Column(Integer, default=0)
    fouls_committed = Column(Integer, default=0)
    fouls_drawn = Column(Integer, default=0)

    # Relationships
    player = relationship("Player", back_populates="season_stats")

    __table_args__ = (
        Index("ix_pss_season", "season"),
        Index("ix_pss_competition", "competition"),
        Index("ix_pss_minutes", "minutes_played"),
        UniqueConstraint("player_id", "season", "competition", name="uq_player_season_comp"),
    )

    def __repr__(self):
        return f"<PlayerSeasonStats(player_id={self.player_id}, season='{self.season}')>"


class PlayerValuation(Base):
    """
    Historical market value records for a player.
    Values are in EUR.
    """
    __tablename__ = "player_valuations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(Integer, ForeignKey("players.player_id"), nullable=False, index=True)
    date = Column(Date, nullable=False)
    market_value_eur = Column(Float, nullable=False)

    # Relationships
    player = relationship("Player", back_populates="valuations")

    __table_args__ = (
        Index("ix_pv_date", "date"),
        Index("ix_pv_value", "market_value_eur"),
    )

    def __repr__(self):
        return f"<PlayerValuation(player_id={self.player_id}, value={self.market_value_eur})>"
