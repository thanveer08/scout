"""
Stats endpoint — exposes the stat registry for the frontend.
"""

from fastapi import APIRouter
from app.services.stat_registry import get_stat_registry

router = APIRouter(prefix="/stats", tags=["Statistics Registry"])


@router.get("")
def list_stats():
    """
    List all rankable statistics with their properties.
    
    The frontend uses this to populate weight sliders and show
    descriptions of what each stat means.
    """
    registry = get_stat_registry()
    return {
        "stats": registry.to_api_response(),
        "total": len(registry.get_all()),
    }


@router.get("/{position_group}")
def list_stats_for_position(position_group: str):
    """
    List stats applicable to a specific position group.
    
    This prevents the UI from showing irrelevant stats 
    (e.g. goalkeeping stats for a forward search).
    """
    valid_positions = {"goalkeeper", "defender", "midfielder", "forward"}
    if position_group not in valid_positions:
        return {
            "error": f"Invalid position_group. Must be one of: {valid_positions}",
            "stats": [],
            "total": 0,
        }

    registry = get_stat_registry()
    position_stats = registry.get_for_position(position_group)
    
    return {
        "position_group": position_group,
        "stats": [
            {
                "name": s.name,
                "display_name": s.display_name,
                "description": s.description,
                "direction": s.direction,
                "unit": s.unit,
                "is_per_90": s.is_per_90,
            }
            for s in position_stats.values()
        ],
        "total": len(position_stats),
    }
