"""
Natural-language scouting endpoints.

POST /scouting/search — Send a plain English request, get ranked players.
POST /scouting/report — Generate an AI report from ranking results.
GET  /scouting/similar/{player_id} — Find similar players.
GET  /scouting/undervalued — Find potentially undervalued players.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional

from app.database import get_db
from app.services.llm_service import get_llm_service
from app.services.ml_service import get_value_model
from app.services.similarity_service import SimilarityService
from app.services.stat_registry import get_stat_registry
from app.services.scoring_engine import ScoringEngine
from app.routers.rank import _build_player_dicts
from app.models.player import Player, PlayerSeasonStats, PlayerValuation

router = APIRouter(prefix="/scouting", tags=["AI Scouting"])


class NaturalLanguageRequest(BaseModel):
    """Natural language scouting request."""
    query: str = Field(
        ...,
        min_length=5,
        max_length=2000,
        description="Describe the player you're looking for in plain English",
    )
    top: int = Field(15, ge=1, le=50)


class ReportRequest(BaseModel):
    """Request to generate a scouting report from ranking results."""
    criteria: dict
    results: list[dict]


class AIConfigRequest(BaseModel):
    """Request to configure or connect the Gemini AI API key."""
    api_key: str = Field(..., min_length=10, description="Google Gemini API Key")
    model_name: Optional[str] = Field("gemini-3.6-flash", description="Target Gemini model")


@router.get("/ai-status")
def get_ai_status():
    """Check whether Google Gemini AI is connected and active."""
    llm = get_llm_service()
    return {
        "connected": llm.is_available,
        "model": llm.model_name,
        "provider": "Google Gemini",
        "mode": "Live Generative AI" if llm.is_available else "Domain-Specific Fallback Engine",
    }


@router.post("/ai-config")
def configure_ai(request: AIConfigRequest):
    """Connect a Gemini API key dynamically and persist to environment."""
    llm = get_llm_service()
    success = llm.update_credentials(request.api_key, request.model_name or "gemini-3.6-flash")
    if not success:
        raise HTTPException(status_code=400, detail="Failed to initialize Gemini with the provided API key.")
    return {
        "success": True,
        "connected": True,
        "model": llm.model_name,
        "message": "Google Gemini AI successfully connected!",
    }


@router.post("/search")
async def natural_language_search(
    request: NaturalLanguageRequest,
    db: Session = Depends(get_db),
):
    """
    Search for players using natural language.

    The LLM converts the request into structured filters and weights,
    which are then validated and executed by the scoring engine.
    
    Example: "Find a young central midfielder under €10M who is good at 
    progressive passing and tackles"
    """
    llm = get_llm_service()
    registry = get_stat_registry()

    # Step 1: Parse natural language → structured request
    parse_result = await llm.parse_scouting_request(
        request.query,
        registry.list_names(),
    )

    if not parse_result.get("success"):
        raise HTTPException(
            status_code=400,
            detail=f"Failed to parse request: {parse_result.get('error', 'Unknown error')}",
        )

    parsed = parse_result["data"]
    raw_filters = parsed.get("filters") or {}
    if not isinstance(raw_filters, dict):
        raw_filters = {}

    # Step 2: Validate parsed weights against registry (security: allowlist)
    engine = ScoringEngine(registry)
    try:
        weights = parsed.get("weights") or {}
        if not isinstance(weights, dict):
            weights = {}
        # Filter out any stat names not in registry (safety) and cast numeric weights safely
        safe_weights = {}
        for k, v in weights.items():
            if not registry.validate_stat_name(k):
                continue
            try:
                num_v = float(v)
            except (TypeError, ValueError):
                continue
            if num_v > 0:
                safe_weights[k] = num_v

        if not safe_weights:
            safe_weights = {"goals_per_90": 0.3, "assists_per_90": 0.3, "passing": 0.2, "minutes": 0.2}

        pos_group = raw_filters.get("position_group")
        if pos_group not in ("goalkeeper", "defender", "midfielder", "forward"):
            pos_group = None

        normalised_weights, warnings = engine.validate_weights(
            safe_weights,
            position_group=pos_group,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Step 3: Build filters
    filters = dict(raw_filters)
    if pos_group:
        filters["position_group"] = pos_group
    else:
        filters.pop("position_group", None)
    season = filters.pop("season", "2025-2026") or "2025-2026"
    filters = {k: v for k, v in filters.items() if v is not None}

    # Step 4: Query and rank
    player_dicts = _build_player_dicts(db, filters, season)

    if not player_dicts:
        return {
            "query": request.query,
            "interpretation": parsed.get("interpretation", ""),
            "source": parse_result.get("source", "unknown"),
            "players": [],
            "total_eligible": 0,
            "weights_used": normalised_weights,
            "filters_applied": filters,
            "warnings": warnings,
        }

    scored = engine.rank_players(
        player_dicts,
        normalised_weights,
        method=parsed.get("normalisation_method", "min_max"),
        position_group=filters.get("position_group"),
    )

    top_scored = scored[:request.top]

    # Format results
    results = []
    for sp in top_scored:
        results.append({
            "player_id": sp.player_id,
            "name": sp.name,
            "age": sp.age,
            "position": sp.position,
            "position_group": sp.position_group,
            "current_club_name": sp.current_club_name,
            "market_value_eur": sp.market_value_eur,
            "image_url": sp.image_url,
            "total_score": sp.total_score,
            "rank": sp.rank,
            "data_coverage": sp.data_coverage,
            "contributions": [
                {
                    "stat_name": c.stat_name,
                    "raw_value": c.raw_value,
                    "normalised_value": c.normalised_value,
                    "weight": c.weight,
                    "weighted_score": c.weighted_score,
                    "direction": c.direction,
                }
                for c in sp.contributions
            ],
        })

    return {
        "query": request.query,
        "interpretation": parsed.get("interpretation", ""),
        "source": parse_result.get("source", "unknown"),
        "model": parse_result.get("model"),
        "players": results,
        "total_eligible": len(player_dicts),
        "weights_used": normalised_weights,
        "filters_applied": filters,
        "warnings": warnings,
    }


@router.post("/report")
async def generate_report(request: ReportRequest):
    """
    Generate an AI scouting report from ranking results.
    
    The report is grounded in the provided data — no invented stats.
    """
    llm = get_llm_service()
    result = await llm.generate_report(request.criteria, request.results)
    return result


@router.get("/similar/{player_id}")
def find_similar_players(
    player_id: int,
    top: int = Query(10, ge=1, le=30),
    db: Session = Depends(get_db),
):
    """
    Find players with similar statistical profiles.
    
    Uses cosine similarity on position-relevant feature vectors.
    """
    registry = get_stat_registry()
    sim_service = SimilarityService(registry)

    # Get target player
    player = db.query(Player).filter(Player.player_id == player_id).first()
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")

    # Get target player stats
    target_stats = (
        db.query(PlayerSeasonStats)
        .filter(PlayerSeasonStats.player_id == player_id)
        .order_by(PlayerSeasonStats.season.desc())
        .first()
    )

    if not target_stats:
        raise HTTPException(status_code=404, detail="No stats found for this player")

    # Get market value
    target_val = (
        db.query(PlayerValuation)
        .filter(PlayerValuation.player_id == player_id)
        .order_by(PlayerValuation.date.desc())
        .first()
    )

    target_dict = _player_to_dict(player, target_stats, target_val)

    # Get all players in same position group
    all_players_query = (
        db.query(Player, PlayerSeasonStats)
        .join(PlayerSeasonStats, Player.player_id == PlayerSeasonStats.player_id)
        .filter(Player.position_group == player.position_group)
        .filter(PlayerSeasonStats.minutes_played >= 450)
    )

    all_player_dicts = []
    for p, s in all_players_query.all():
        v = (
            db.query(PlayerValuation)
            .filter(PlayerValuation.player_id == p.player_id)
            .order_by(PlayerValuation.date.desc())
            .first()
        )
        all_player_dicts.append(_player_to_dict(p, s, v))

    similar = sim_service.find_similar(
        target_dict, all_player_dicts,
        position_group=player.position_group,
        top_n=top,
    )

    return {
        "target_player": {
            "player_id": player.player_id,
            "name": player.name,
            "position": player.position,
            "position_group": player.position_group,
            "current_club_name": player.current_club_name,
        },
        "similar_players": similar,
        "total_compared": len(all_player_dicts),
        "method": "cosine_similarity",
    }


@router.get("/undervalued")
def find_undervalued(
    position_group: Optional[str] = Query(None),
    min_minutes: int = Query(900, ge=0),
    top: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_db),
):
    """
    Find potentially undervalued players using the ML value model.
    
    Players where predicted value > actual value may be worth investigating.
    This is a screening signal, not proof of undervaluation.
    """
    model = get_value_model()

    if not model.is_trained:
        # Try to train on the fly
        player_dicts = _build_player_dicts(
            db, {"min_minutes": min_minutes}, "2025-2026"
        )
        if player_dicts:
            metrics = model.train(player_dicts)
            if "error" in metrics:
                raise HTTPException(status_code=500, detail=metrics["error"])
        else:
            raise HTTPException(
                status_code=500,
                detail="No data available to train the value model",
            )

    # Get all eligible players
    filters = {"min_minutes": min_minutes}
    if position_group:
        filters["position_group"] = position_group

    player_dicts = _build_player_dicts(db, filters, "2025-2026")
    if not player_dicts:
        return {"players": [], "model_metrics": model.metrics}

    predictions = model.predict(player_dicts)

    # Sort by value gap (most undervalued first)
    undervalued = [
        p for p in predictions
        if p.get("potentially_undervalued") and p.get("value_gap_eur", 0) > 0
    ]
    undervalued.sort(key=lambda x: x.get("value_gap_eur", 0), reverse=True)

    return {
        "players": undervalued[:top],
        "total_analysed": len(player_dicts),
        "total_undervalued": len(undervalued),
        "model_metrics": model.metrics,
        "disclaimer": (
            "Value estimates are model predictions based on historical patterns. "
            "They do not guarantee actual market value or player quality. "
            "Use as a screening signal only."
        ),
    }


def _player_to_dict(player, stats, valuation=None) -> dict:
    """Convert ORM objects to a flat dict for services."""
    d = {
        "player_id": player.player_id,
        "name": player.name,
        "age": player.age,
        "position": player.position,
        "position_group": player.position_group,
        "current_club_name": player.current_club_name,
        "image_url": player.image_url,
        "market_value_eur": valuation.market_value_eur if valuation else None,
        "league": stats.competition if stats else None,
    }
    if stats:
        for col in [
            "minutes_played", "goals", "assists", "goals_per_90", "assists_per_90",
            "xg", "xa", "xg_per_90", "xa_per_90",
            "passes_completed_pct", "key_passes_per_90",
            "progressive_passes_per_90", "progressive_carries_per_90",
            "tackles_per_90", "interceptions_per_90",
            "aerial_duels_won_pct", "dribbles_completed", "dribbles_completed_pct",
            "shots_on_target_pct", "crosses_per_90", "through_balls",
            "long_balls_completed_pct", "blocks", "clearances",
            "yellow_cards", "red_cards",
        ]:
            d[col] = getattr(stats, col, None)
    return d
