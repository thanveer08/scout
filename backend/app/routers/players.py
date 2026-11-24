"""
Player endpoints — search, list, and view player details.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional

from app.database import get_db
from app.models.player import Player, PlayerSeasonStats, PlayerValuation
from app.schemas.player import (
    PlayerResponse, PlayerDetailResponse, PlayerListResponse,
    SeasonStatsResponse,
)

router = APIRouter(prefix="/players", tags=["Players"])


@router.get("", response_model=PlayerListResponse)
def list_players(
    name: Optional[str] = Query(None, description="Search by name (partial, case-insensitive)"),
    position_group: Optional[str] = Query(None),
    league: Optional[str] = Query(None),
    nationality: Optional[str] = Query(None),
    min_age: Optional[int] = Query(None, ge=15, le=50),
    max_age: Optional[int] = Query(None, ge=15, le=50),
    min_market_value: Optional[float] = Query(None, ge=0),
    max_market_value: Optional[float] = Query(None, ge=0),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """
    Search and filter players with pagination.
    """
    query = db.query(Player)

    if name:
        search_term = name.strip()
        # Accent-resilient wildcarding (e.g. 'mbappe' matches 'Mbappé', 'odegaard' matches 'Ødegaard')
        fuzzy_term = (
            search_term
            .replace('e', '_').replace('é', '_').replace('è', '_')
            .replace('o', '_').replace('ø', '_').replace('ö', '_')
            .replace('u', '_').replace('ü', '_')
            .replace('a', '_').replace('á', '_').replace('ä', '_')
            .replace('i', '_').replace('í', '_')
            .replace('c', '_').replace('ç', '_')
        )
        from sqlalchemy import or_
        query = query.filter(or_(
            Player.name.ilike(f"%{search_term}%"),
            Player.name.ilike(f"%{fuzzy_term}%")
        ))
    if position_group:
        query = query.filter(Player.position_group == position_group)
    if nationality:
        query = query.filter(Player.nationality.ilike(f"%{nationality}%"))
    if min_age:
        query = query.filter(Player.age >= min_age)
    if max_age:
        query = query.filter(Player.age <= max_age)

    # Count total
    total = query.count()

    # Paginate with relevance ordering when search term provided
    if name:
        from sqlalchemy import case
        search_term = name.strip()
        query = query.order_by(
            case(
                (Player.name.ilike(search_term), 0),
                (Player.name.ilike(f"{search_term}%"), 1),
                else_=2
            ),
            Player.name
        )
    else:
        query = query.order_by(Player.name)

    players = query.offset((page - 1) * per_page).limit(per_page).all()

    # Get latest market values for displayed players
    player_ids = [p.player_id for p in players]
    value_map = _get_latest_values(db, player_ids)

    # Apply value filters if needed
    result_players = []
    for p in players:
        mv = value_map.get(p.player_id)
        if min_market_value and (mv is None or mv < min_market_value):
            total -= 1
            continue
        if max_market_value and mv and mv > max_market_value:
            total -= 1
            continue

        result_players.append(PlayerResponse(
            player_id=p.player_id,
            name=p.name,
            age=p.age,
            nationality=p.nationality,
            position=p.position,
            position_group=p.position_group,
            current_club_name=p.current_club_name,
            market_value_eur=mv,
            image_url=p.image_url,
        ))

    total_pages = max(1, (total + per_page - 1) // per_page)

    return PlayerListResponse(
        players=result_players,
        total=total,
        page=page,
        per_page=per_page,
        total_pages=total_pages,
    )


@router.get("/{player_id}", response_model=PlayerDetailResponse)
def get_player(player_id: int, db: Session = Depends(get_db)):
    """Get full player details including season stats and valuation history."""
    player = db.query(Player).filter(Player.player_id == player_id).first()
    if not player:
        raise HTTPException(status_code=404, detail=f"Player with id {player_id} not found")

    # Season stats
    stats = (
        db.query(PlayerSeasonStats)
        .filter(PlayerSeasonStats.player_id == player_id)
        .order_by(PlayerSeasonStats.season.desc())
        .all()
    )

    # Valuations
    valuations = (
        db.query(PlayerValuation)
        .filter(PlayerValuation.player_id == player_id)
        .order_by(PlayerValuation.date.desc())
        .all()
    )

    latest_value = valuations[0].market_value_eur if valuations else None
    league = stats[0].competition if stats else None

    season_stats_response = [
        SeasonStatsResponse(
            season=s.season,
            competition=s.competition,
            minutes_played=s.minutes_played,
            appearances=s.appearances,
            goals=s.goals,
            assists=s.assists,
            goals_per_90=s.goals_per_90,
            assists_per_90=s.assists_per_90,
            xg=s.xg,
            xa=s.xa,
            xg_per_90=s.xg_per_90,
            xa_per_90=s.xa_per_90,
            passes_completed_pct=s.passes_completed_pct,
            key_passes=s.key_passes,
            key_passes_per_90=s.key_passes_per_90,
            progressive_passes=s.progressive_passes,
            progressive_passes_per_90=s.progressive_passes_per_90,
            progressive_carries=s.progressive_carries,
            progressive_carries_per_90=s.progressive_carries_per_90,
            tackles=s.tackles,
            tackles_per_90=s.tackles_per_90,
            interceptions=s.interceptions,
            interceptions_per_90=s.interceptions_per_90,
            aerial_duels_won_pct=s.aerial_duels_won_pct,
            dribbles_completed=s.dribbles_completed,
            dribbles_completed_pct=s.dribbles_completed_pct,
            shots_on_target_pct=s.shots_on_target_pct,
            yellow_cards=s.yellow_cards,
            red_cards=s.red_cards,
        )
        for s in stats
    ]

    valuation_history = [
        {"date": v.date.isoformat(), "market_value_eur": v.market_value_eur}
        for v in valuations
    ]

    return PlayerDetailResponse(
        player_id=player.player_id,
        name=player.name,
        age=player.age,
        date_of_birth=player.date_of_birth,
        nationality=player.nationality,
        position=player.position,
        position_group=player.position_group,
        height_cm=player.height_cm,
        foot=player.foot,
        current_club_name=player.current_club_name,
        market_value_eur=latest_value,
        image_url=player.image_url,
        league=league,
        season_stats=season_stats_response,
        valuation_history=valuation_history,
    )


def _get_latest_values(db: Session, player_ids: list[int]) -> dict[int, float]:
    """Get the latest market value for each player."""
    if not player_ids:
        return {}

    valuations = (
        db.query(PlayerValuation)
        .filter(PlayerValuation.player_id.in_(player_ids))
        .order_by(PlayerValuation.date.desc())
        .all()
    )

    value_map = {}
    for v in valuations:
        if v.player_id not in value_map:
            value_map[v.player_id] = v.market_value_eur

    return value_map
