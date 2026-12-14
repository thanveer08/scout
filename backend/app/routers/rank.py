"""
Ranking endpoint — the core feature of AI Scout.

POST /rank accepts weights and filters, runs the scoring engine,
and returns ranked players with per-stat breakdowns.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.database import get_db
from app.schemas.ranking import (
    RankRequest, RankResponse, RankMetadata,
    PlayerScoreBreakdown, StatContribution as StatContribSchema,
)
from app.services.scoring_engine import ScoringEngine
from app.services.stat_registry import get_stat_registry
from app.models.player import Player, PlayerSeasonStats, PlayerValuation

router = APIRouter(prefix="/rank", tags=["Ranking"])


def _build_player_dicts(
    db: Session, filters: dict, season: str
) -> list[dict]:
    """
    Query database and build player dicts with all stat columns
    that the scoring engine needs.
    """
    query = (
        db.query(Player, PlayerSeasonStats)
        .join(PlayerSeasonStats, Player.player_id == PlayerSeasonStats.player_id)
        .filter(PlayerSeasonStats.season == season)
    )

    # Apply filters using safe, whitelisted fields only
    if filters.get("position_group"):
        query = query.filter(Player.position_group == filters["position_group"])
    if filters.get("min_age"):
        query = query.filter(Player.age >= filters["min_age"])
    if filters.get("max_age"):
        query = query.filter(Player.age <= filters["max_age"])
    if filters.get("min_minutes"):
        query = query.filter(PlayerSeasonStats.minutes_played >= filters["min_minutes"])
    if filters.get("league"):
        query = query.filter(PlayerSeasonStats.competition == filters["league"])
    if filters.get("competition"):
        query = query.filter(PlayerSeasonStats.competition == filters["competition"])

    results = query.all()

    # Get latest market values
    value_map = {}
    if results:
        player_ids = [p.player_id for p, _ in results]
        valuations = (
            db.query(PlayerValuation)
            .filter(PlayerValuation.player_id.in_(player_ids))
            .order_by(PlayerValuation.date.desc())
            .all()
        )
        for v in valuations:
            if v.player_id not in value_map:
                value_map[v.player_id] = v.market_value_eur

    # Apply value filters
    player_dicts = []
    for player, stats in results:
        mv = value_map.get(player.player_id)

        if filters.get("max_market_value") and mv and mv > filters["max_market_value"]:
            continue
        if filters.get("min_market_value") and (mv is None or mv < filters["min_market_value"]):
            continue

        d = {
            "player_id": player.player_id,
            "name": player.name,
            "age": player.age,
            "position": player.position,
            "position_group": player.position_group,
            "current_club_name": player.current_club_name,
            "market_value_eur": mv,
            "image_url": player.image_url,
            # All stat columns
            "minutes_played": stats.minutes_played,
            "goals": stats.goals,
            "assists": stats.assists,
            "goals_per_90": stats.goals_per_90,
            "assists_per_90": stats.assists_per_90,
            "xg": stats.xg,
            "xa": stats.xa,
            "xg_per_90": stats.xg_per_90,
            "xa_per_90": stats.xa_per_90,
            "passes_completed_pct": stats.passes_completed_pct,
            "key_passes_per_90": stats.key_passes_per_90,
            "progressive_passes_per_90": stats.progressive_passes_per_90,
            "through_balls": stats.through_balls,
            "long_balls_completed_pct": stats.long_balls_completed_pct,
            "crosses_per_90": stats.crosses_per_90,
            "progressive_carries_per_90": stats.progressive_carries_per_90,
            "dribbles_completed": stats.dribbles_completed,
            "dribbles_completed_pct": stats.dribbles_completed_pct,
            "tackles_per_90": stats.tackles_per_90,
            "interceptions_per_90": stats.interceptions_per_90,
            "aerial_duels_won_pct": stats.aerial_duels_won_pct,
            "shots_on_target_pct": stats.shots_on_target_pct,
            "yellow_cards": stats.yellow_cards,
            "red_cards": stats.red_cards,
        }
        player_dicts.append(d)

    return player_dicts


@router.post("", response_model=RankResponse)
def rank_players(request: RankRequest, db: Session = Depends(get_db)):
    """
    Rank players using custom weights and filters.

    The scoring engine:
    1. Validates all stat names against the registry (security: allowlist).
    2. Queries the database using safe, parameterised filters.
    3. Normalises stats within the comparison group.
    4. Applies weighted scoring and returns breakdowns.
    """
    registry = get_stat_registry()
    engine = ScoringEngine(registry)

    # Validate and normalise weights
    try:
        normalised_weights, warnings = engine.validate_weights(
            request.weights,
            position_group=request.filters.position_group,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Build filter dict
    season = request.filters.season or "2025-2026"
    filters = {
        "position_group": request.filters.position_group,
        "min_age": request.filters.min_age,
        "max_age": request.filters.max_age,
        "min_minutes": request.filters.min_minutes,
        "max_market_value": request.filters.max_market_value,
        "min_market_value": request.filters.min_market_value,
        "league": request.filters.league,
        "competition": request.filters.competition,
    }
    filters = {k: v for k, v in filters.items() if v is not None}

    # Query players
    player_dicts = _build_player_dicts(db, filters, season)

    if not player_dicts:
        return RankResponse(
            players=[],
            metadata=RankMetadata(
                total_eligible_players=0,
                returned_count=0,
                normalisation_method=request.normalisation_method,
                weights_normalised=normalised_weights,
                filters_applied=filters,
                season=season,
            ),
        )

    # Score and rank
    scored = engine.rank_players(
        player_dicts,
        normalised_weights,
        method=request.normalisation_method,
        position_group=request.filters.position_group,
    )

    # Limit to top N
    top_scored = scored[:request.top]

    # Convert to response schema
    response_players = []
    for sp in top_scored:
        contribs = [
            StatContribSchema(
                stat_name=c.stat_name,
                raw_value=c.raw_value,
                normalised_value=c.normalised_value,
                weight=c.weight,
                weighted_score=c.weighted_score,
                direction=c.direction,
            )
            for c in sp.contributions
        ]

        response_players.append(PlayerScoreBreakdown(
            player_id=sp.player_id,
            name=sp.name,
            age=sp.age,
            position=sp.position,
            position_group=sp.position_group,
            current_club_name=sp.current_club_name,
            market_value_eur=sp.market_value_eur,
            image_url=sp.image_url,
            total_score=sp.total_score,
            rank=sp.rank,
            contributions=contribs,
            data_coverage=sp.data_coverage,
        ))

    return RankResponse(
        players=response_players,
        metadata=RankMetadata(
            total_eligible_players=len(player_dicts),
            returned_count=len(top_scored),
            normalisation_method=request.normalisation_method,
            weights_normalised=normalised_weights,
            filters_applied=filters,
            season=season,
        ),
    )
