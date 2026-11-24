"""
Scouting Profile endpoints — CRUD for saved scouting formulas.

Users can save weight+filter combinations (like "Cheap Young Playmaker")
and re-run them later.
"""

import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.profile import ScoutingProfile
from app.schemas.profile import ProfileCreate, ProfileUpdate, ProfileResponse
from app.schemas.ranking import RankRequest, RankFilters, RankResponse
from app.routers.auth import require_auth
from app.routers.rank import rank_players as do_rank

router = APIRouter(prefix="/profiles", tags=["Scouting Profiles"])


def _profile_to_response(profile: ScoutingProfile) -> ProfileResponse:
    """Convert a ScoutingProfile ORM object to a response schema."""
    return ProfileResponse(
        profile_id=profile.profile_id,
        user_id=profile.user_id,
        name=profile.name,
        description=profile.description,
        weights=json.loads(profile.weights_json),
        filters=json.loads(profile.filters_json),
        normalisation_method=profile.normalisation_method,
        top_n=profile.top_n,
        created_at=profile.created_at,
        updated_at=profile.updated_at,
    )


@router.get("", response_model=list[ProfileResponse])
def list_profiles(
    current_user: User = Depends(require_auth),
    db: Session = Depends(get_db),
):
    """List all scouting profiles for the authenticated user."""
    profiles = (
        db.query(ScoutingProfile)
        .filter(ScoutingProfile.user_id == current_user.user_id)
        .order_by(ScoutingProfile.created_at.desc())
        .all()
    )
    return [_profile_to_response(p) for p in profiles]


@router.post("", response_model=ProfileResponse, status_code=201)
def create_profile(
    request: ProfileCreate,
    current_user: User = Depends(require_auth),
    db: Session = Depends(get_db),
):
    """Create a new scouting profile."""
    profile = ScoutingProfile(
        user_id=current_user.user_id,
        name=request.name,
        description=request.description,
        weights_json=json.dumps(request.weights),
        filters_json=json.dumps(request.filters),
        normalisation_method=request.normalisation_method,
        top_n=request.top_n,
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)

    return _profile_to_response(profile)


@router.get("/{profile_id}", response_model=ProfileResponse)
def get_profile(
    profile_id: int,
    current_user: User = Depends(require_auth),
    db: Session = Depends(get_db),
):
    """Get a specific scouting profile."""
    profile = (
        db.query(ScoutingProfile)
        .filter(
            ScoutingProfile.profile_id == profile_id,
            ScoutingProfile.user_id == current_user.user_id,
        )
        .first()
    )
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return _profile_to_response(profile)


@router.put("/{profile_id}", response_model=ProfileResponse)
def update_profile(
    profile_id: int,
    request: ProfileUpdate,
    current_user: User = Depends(require_auth),
    db: Session = Depends(get_db),
):
    """Update an existing scouting profile."""
    profile = (
        db.query(ScoutingProfile)
        .filter(
            ScoutingProfile.profile_id == profile_id,
            ScoutingProfile.user_id == current_user.user_id,
        )
        .first()
    )
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    if request.name is not None:
        profile.name = request.name
    if request.description is not None:
        profile.description = request.description
    if request.weights is not None:
        profile.weights_json = json.dumps(request.weights)
    if request.filters is not None:
        profile.filters_json = json.dumps(request.filters)
    if request.normalisation_method is not None:
        profile.normalisation_method = request.normalisation_method
    if request.top_n is not None:
        profile.top_n = request.top_n

    db.commit()
    db.refresh(profile)

    return _profile_to_response(profile)


@router.delete("/{profile_id}", status_code=204)
def delete_profile(
    profile_id: int,
    current_user: User = Depends(require_auth),
    db: Session = Depends(get_db),
):
    """Delete a scouting profile."""
    profile = (
        db.query(ScoutingProfile)
        .filter(
            ScoutingProfile.profile_id == profile_id,
            ScoutingProfile.user_id == current_user.user_id,
        )
        .first()
    )
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    db.delete(profile)
    db.commit()


@router.post("/{profile_id}/run", response_model=RankResponse)
def run_profile(
    profile_id: int,
    current_user: User = Depends(require_auth),
    db: Session = Depends(get_db),
):
    """
    Run a saved scouting profile — re-executes the saved weights and filters
    against the current database.
    """
    profile = (
        db.query(ScoutingProfile)
        .filter(
            ScoutingProfile.profile_id == profile_id,
            ScoutingProfile.user_id == current_user.user_id,
        )
        .first()
    )
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    weights = json.loads(profile.weights_json)
    filters_data = json.loads(profile.filters_json)

    rank_request = RankRequest(
        weights=weights,
        filters=RankFilters(**filters_data),
        top=profile.top_n,
        normalisation_method=profile.normalisation_method,
    )

    return do_rank(rank_request, db)
