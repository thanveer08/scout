"""
Shortlist endpoints — bookmark players for later review.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.player import Player
from app.models.profile import Shortlist
from app.schemas.profile import ShortlistCreate, ShortlistResponse
from app.routers.auth import require_auth

router = APIRouter(prefix="/shortlist", tags=["Shortlist"])


@router.get("", response_model=list[ShortlistResponse])
def get_shortlist(
    current_user: User = Depends(require_auth),
    db: Session = Depends(get_db),
):
    """Get all shortlisted players for the authenticated user."""
    items = (
        db.query(Shortlist)
        .filter(Shortlist.user_id == current_user.user_id)
        .order_by(Shortlist.created_at.desc())
        .all()
    )

    results = []
    for item in items:
        player = db.query(Player).filter(Player.player_id == item.player_id).first()
        results.append(ShortlistResponse(
            id=item.id,
            user_id=item.user_id,
            player_id=item.player_id,
            player_name=player.name if player else None,
            player_position=player.position if player else None,
            player_club=player.current_club_name if player else None,
            image_url=player.image_url if player else None,
            note=item.note,
            created_at=item.created_at,
        ))

    return results


@router.post("", response_model=ShortlistResponse, status_code=201)
def add_to_shortlist(
    request: ShortlistCreate,
    current_user: User = Depends(require_auth),
    db: Session = Depends(get_db),
):
    """Add a player to the shortlist."""
    # Check player exists
    player = db.query(Player).filter(Player.player_id == request.player_id).first()
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")

    # Check for duplicate
    existing = (
        db.query(Shortlist)
        .filter(
            Shortlist.user_id == current_user.user_id,
            Shortlist.player_id == request.player_id,
        )
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="Player already in shortlist")

    item = Shortlist(
        user_id=current_user.user_id,
        player_id=request.player_id,
        note=request.note,
    )
    db.add(item)
    db.commit()
    db.refresh(item)

    return ShortlistResponse(
        id=item.id,
        user_id=item.user_id,
        player_id=item.player_id,
        player_name=player.name,
        player_position=player.position,
        player_club=player.current_club_name,
        image_url=player.image_url,
        note=item.note,
        created_at=item.created_at,
    )


@router.delete("/{shortlist_id}", status_code=204)
def remove_from_shortlist(
    shortlist_id: int,
    current_user: User = Depends(require_auth),
    db: Session = Depends(get_db),
):
    """Remove a player from the shortlist."""
    item = (
        db.query(Shortlist)
        .filter(
            Shortlist.id == shortlist_id,
            Shortlist.user_id == current_user.user_id,
        )
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Shortlist entry not found")

    db.delete(item)
    db.commit()
