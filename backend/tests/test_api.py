"""
API integration tests — test the FastAPI endpoints end-to-end.
"""

import pytest
from fastapi.testclient import TestClient

# Setup: need to ensure DB is populated before tests
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.main import app
from app.database import init_db, SessionLocal
from app.data.etl import run_etl
from app.models.player import Player


@pytest.fixture(scope="module")
def client():
    """Create a test client with a populated database."""
    # Ensure DB exists and has data
    init_db()
    db = SessionLocal()
    try:
        count = db.query(Player).count()
        if count == 0:
            run_etl(num_players=100)  # Smaller dataset for tests
    finally:
        db.close()

    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="module")
def auth_token(client):
    """Register a test user and return the auth token."""
    response = client.post("/auth/register", json={
        "email": "test@example.com",
        "username": "testuser",
        "password": "testpass123",
    })
    if response.status_code == 201:
        return response.json()["access_token"]
    # If already exists, login
    response = client.post("/auth/login", json={
        "email": "test@example.com",
        "password": "testpass123",
    })
    return response.json()["access_token"]


class TestRootEndpoints:
    def test_root(self, client):
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "AI Scout"

    def test_health(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["players_in_db"] > 0


class TestPlayersEndpoints:
    def test_list_players(self, client):
        response = client.get("/players")
        assert response.status_code == 200
        data = response.json()
        assert "players" in data
        assert data["total"] > 0
        assert len(data["players"]) <= data["per_page"]

    def test_search_by_name(self, client):
        response = client.get("/players", params={"name": "a"})
        assert response.status_code == 200

    def test_filter_by_position(self, client):
        response = client.get("/players", params={"position_group": "midfielder"})
        assert response.status_code == 200
        data = response.json()
        for player in data["players"]:
            assert player["position_group"] == "midfielder"

    def test_pagination(self, client):
        response = client.get("/players", params={"page": 1, "per_page": 5})
        assert response.status_code == 200
        data = response.json()
        assert len(data["players"]) <= 5

    def test_player_detail(self, client):
        # Get first player
        response = client.get("/players", params={"per_page": 1})
        players = response.json()["players"]
        if players:
            pid = players[0]["player_id"]
            response = client.get(f"/players/{pid}")
            assert response.status_code == 200
            data = response.json()
            assert data["player_id"] == pid
            assert "season_stats" in data

    def test_player_not_found(self, client):
        response = client.get("/players/999999")
        assert response.status_code == 404


class TestRankEndpoint:
    def test_basic_ranking(self, client):
        response = client.post("/rank", json={
            "weights": {"passing": 0.5, "age": 0.5},
            "top": 5,
        })
        assert response.status_code == 200
        data = response.json()
        assert len(data["players"]) <= 5
        assert "metadata" in data

    def test_ranking_with_filters(self, client):
        response = client.post("/rank", json={
            "filters": {"position_group": "midfielder", "max_age": 25},
            "weights": {"passing": 0.4, "goals_per_90": 0.3, "age": 0.3},
            "top": 10,
        })
        assert response.status_code == 200
        data = response.json()
        for player in data["players"]:
            assert player["position_group"] == "midfielder"
            assert player["age"] is None or player["age"] <= 25

    def test_score_breakdown_included(self, client):
        response = client.post("/rank", json={
            "weights": {"passing": 1.0},
            "top": 3,
        })
        data = response.json()
        if data["players"]:
            player = data["players"][0]
            assert "contributions" in player
            assert len(player["contributions"]) > 0
            assert "stat_name" in player["contributions"][0]

    def test_unknown_stat_rejected(self, client):
        response = client.post("/rank", json={
            "weights": {"totally_fake_stat": 1.0},
        })
        assert response.status_code == 400

    def test_empty_weights_rejected(self, client):
        response = client.post("/rank", json={
            "weights": {},
        })
        assert response.status_code == 422  # Validation error

    def test_percentile_normalisation(self, client):
        response = client.post("/rank", json={
            "weights": {"passing": 1.0},
            "normalisation_method": "percentile",
            "top": 5,
        })
        assert response.status_code == 200

    def test_invalid_normalisation_method(self, client):
        response = client.post("/rank", json={
            "weights": {"passing": 1.0},
            "normalisation_method": "invalid_method",
        })
        assert response.status_code == 422


class TestStatsEndpoint:
    def test_list_all_stats(self, client):
        response = client.get("/stats")
        assert response.status_code == 200
        data = response.json()
        assert "stats" in data
        assert data["total"] > 0
        stat = data["stats"][0]
        assert "name" in stat
        assert "direction" in stat
        assert "applicable_positions" in stat

    def test_stats_for_position(self, client):
        response = client.get("/stats/midfielder")
        assert response.status_code == 200
        data = response.json()
        assert data["position_group"] == "midfielder"
        assert data["total"] > 0


class TestAuthEndpoints:
    def test_register_new_user(self, client):
        response = client.post("/auth/register", json={
            "email": "new@example.com",
            "username": "newuser",
            "password": "password123",
        })
        # Could be 201 (new) or 400 (already exists)
        assert response.status_code in [201, 400]

    def test_login(self, client):
        # Register first
        client.post("/auth/register", json={
            "email": "login_test@example.com",
            "username": "logintest",
            "password": "password123",
        })
        # Then login
        response = client.post("/auth/login", json={
            "email": "login_test@example.com",
            "password": "password123",
        })
        assert response.status_code == 200
        assert "access_token" in response.json()

    def test_login_wrong_password(self, client):
        response = client.post("/auth/login", json={
            "email": "login_test@example.com",
            "password": "wrongpassword",
        })
        assert response.status_code == 401

    def test_get_me_authenticated(self, client, auth_token):
        response = client.get(
            "/auth/me",
            headers={"Authorization": f"Bearer {auth_token}"},
        )
        assert response.status_code == 200
        assert response.json()["email"] == "test@example.com"

    def test_get_me_unauthenticated(self, client):
        response = client.get("/auth/me")
        assert response.status_code == 401


class TestScoutingEndpoints:
    def test_natural_language_search(self, client):
        response = client.post("/scouting/search", json={
            "query": "Find a young midfielder who is good at passing",
            "top": 5,
        })
        assert response.status_code == 200
        data = response.json()
        assert "players" in data
        assert "interpretation" in data

    def test_similar_players(self, client):
        # Get a player ID first
        response = client.get("/players", params={"per_page": 1, "position_group": "midfielder"})
        players = response.json()["players"]
        if players:
            pid = players[0]["player_id"]
            response = client.get(f"/scouting/similar/{pid}")
            assert response.status_code == 200
            data = response.json()
            assert "similar_players" in data

    def test_undervalued_players(self, client):
        response = client.get("/scouting/undervalued", params={"top": 5})
        assert response.status_code == 200
        data = response.json()
        assert "players" in data


class TestSecurityValidation:
    """Test that malicious input is properly rejected."""

    def test_sql_injection_in_name(self, client):
        response = client.get("/players", params={"name": "'; DROP TABLE players; --"})
        assert response.status_code == 200  # Should not crash

    def test_extremely_large_top(self, client):
        response = client.post("/rank", json={
            "weights": {"passing": 1.0},
            "top": 999999,
        })
        # Should be rejected by validation (max 200)
        assert response.status_code == 422

    def test_negative_weight(self, client):
        response = client.post("/rank", json={
            "weights": {"passing": -1.0},
        })
        assert response.status_code in [400, 422]
