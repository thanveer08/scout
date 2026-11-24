"""
Tests for the Scoring Engine — the core deterministic logic.

These tests reproduce the worked example from the project document:

Three players:
    Rahul:  age=21, passing=78, value=8M
    Marco:  age=29, passing=88, value=25M
    Diego:  age=24, passing=82, value=12M

After min-max normalisation (age and value flipped):
    Rahul:  passing=0,   age=100, value=100
    Marco:  passing=100, age=0,   value=0
    Diego:  passing=40,  age=62.5, value=76.5  (approx)

Formula A (40% passing, 30% age, 30% value):
    Rahul: 0*0.4 + 100*0.3 + 100*0.3 = 60.0
    Diego: 40*0.4 + 62.5*0.3 + 76.5*0.3 = 57.7 (approx)
    Marco: 100*0.4 + 0*0.3 + 0*0.3 = 40.0

Formula B (80% passing, 10% age, 10% value):
    Marco: 100*0.8 + 0*0.1 + 0*0.1 = 80.0
    Diego: 40*0.8 + 62.5*0.1 + 76.5*0.1 = 45.9 (approx)
    Rahul: 0*0.8 + 100*0.1 + 100*0.1 = 20.0

If these tests pass, the core logic is correct.
"""

import pytest
from app.services.scoring_engine import ScoringEngine
from app.services.stat_registry import StatRegistry


@pytest.fixture
def registry():
    return StatRegistry()


@pytest.fixture
def engine(registry):
    return ScoringEngine(registry)


@pytest.fixture
def sample_players():
    """The three worked-example players."""
    return [
        {
            "player_id": 1, "name": "Rahul",
            "age": 21, "passes_completed_pct": 78, "market_value_eur": 8_000_000,
            "position": "Central Midfielder", "position_group": "midfielder",
            "current_club_name": "Test FC",
        },
        {
            "player_id": 2, "name": "Marco",
            "age": 29, "passes_completed_pct": 88, "market_value_eur": 25_000_000,
            "position": "Central Midfielder", "position_group": "midfielder",
            "current_club_name": "Example United",
        },
        {
            "player_id": 3, "name": "Diego",
            "age": 24, "passes_completed_pct": 82, "market_value_eur": 12_000_000,
            "position": "Central Midfielder", "position_group": "midfielder",
            "current_club_name": "Sample City",
        },
    ]


class TestNormalisationMinMax:
    """Test the min-max normalisation function."""

    def test_basic_normalisation(self, engine):
        values = [10.0, 20.0, 30.0]
        result = engine._normalise_min_max(values)
        assert result == [0.0, 50.0, 100.0]

    def test_all_same_values(self, engine):
        """Edge case: all values identical — should return 50.0 (not divide by zero)."""
        values = [5.0, 5.0, 5.0]
        result = engine._normalise_min_max(values)
        assert all(v == 50.0 for v in result)

    def test_none_values(self, engine):
        """Missing values should get 0.0."""
        values = [10.0, None, 30.0]
        result = engine._normalise_min_max(values)
        assert result[1] == 0.0
        assert result[0] == 0.0   # min
        assert result[2] == 100.0  # max

    def test_all_none(self, engine):
        values = [None, None, None]
        result = engine._normalise_min_max(values)
        assert result == [0.0, 0.0, 0.0]

    def test_single_value(self, engine):
        values = [42.0]
        result = engine._normalise_min_max(values)
        assert result == [50.0]  # Single value gets 50

    def test_two_values(self, engine):
        values = [0.0, 100.0]
        result = engine._normalise_min_max(values)
        assert result == [0.0, 100.0]


class TestNormalisationPercentile:
    """Test the percentile-rank normalisation function."""

    def test_basic_percentile(self, engine):
        values = [10.0, 20.0, 30.0]
        result = engine._normalise_percentile(values)
        assert result[0] == 0.0    # Lowest
        assert result[1] == 50.0   # Middle
        assert result[2] == 100.0  # Highest

    def test_five_values(self, engine):
        values = [1.0, 2.0, 3.0, 4.0, 5.0]
        result = engine._normalise_percentile(values)
        assert result[0] == 0.0
        assert result[2] == 50.0
        assert result[4] == 100.0


class TestWeightValidation:
    """Test weight validation and normalisation."""

    def test_valid_weights(self, engine):
        weights = {"passing": 0.4, "age": 0.3, "value": 0.3}
        normalised, warnings = engine.validate_weights(weights)
        assert abs(sum(normalised.values()) - 1.0) < 0.001

    def test_unknown_stat_rejected(self, engine):
        weights = {"invented_stat_xyz": 0.5, "passing": 0.5}
        with pytest.raises(ValueError, match="Unknown stat"):
            engine.validate_weights(weights)

    def test_zero_weights_ignored(self, engine):
        weights = {"passing": 0.5, "age": 0.0, "value": 0.5}
        normalised, _ = engine.validate_weights(weights)
        assert "age" not in normalised  # Zero weight excluded

    def test_weights_renormalised(self, engine):
        """Weights that don't sum to 1.0 should be renormalised."""
        weights = {"passing": 2.0, "age": 1.0}
        normalised, _ = engine.validate_weights(weights)
        assert abs(normalised["passing"] - 2/3) < 0.001
        assert abs(normalised["age"] - 1/3) < 0.001


class TestWorkedExample:
    """
    Reproduce the exact worked example from the project document.
    This is the reference test — if this passes, the engine is correct.
    """

    def test_formula_a(self, engine, sample_players):
        """
        Formula A: 40% passing, 30% age, 30% value
        Expected: Rahul=60, Diego≈57.7, Marco=40
        """
        weights = {"passing": 0.4, "age": 0.3, "value": 0.3}
        normalised_weights, _ = engine.validate_weights(weights)

        scored = engine.rank_players(
            sample_players, normalised_weights, method="min_max"
        )

        # Find players by name
        rahul = next(p for p in scored if p.name == "Rahul")
        marco = next(p for p in scored if p.name == "Marco")
        diego = next(p for p in scored if p.name == "Diego")

        assert abs(rahul.total_score - 60.0) < 1.0
        assert abs(marco.total_score - 40.0) < 1.0
        assert abs(diego.total_score - 57.7) < 2.0  # Approximate

        # Ranking order
        assert rahul.rank < diego.rank < marco.rank

    def test_formula_b(self, engine, sample_players):
        """
        Formula B: 80% passing, 10% age, 10% value
        Expected: Marco=80, Diego≈45.9, Rahul=20
        """
        weights = {"passing": 0.8, "age": 0.1, "value": 0.1}
        normalised_weights, _ = engine.validate_weights(weights)

        scored = engine.rank_players(
            sample_players, normalised_weights, method="min_max"
        )

        marco = next(p for p in scored if p.name == "Marco")
        rahul = next(p for p in scored if p.name == "Rahul")
        diego = next(p for p in scored if p.name == "Diego")

        assert abs(marco.total_score - 80.0) < 1.0
        assert abs(rahul.total_score - 20.0) < 1.0
        assert abs(diego.total_score - 45.9) < 2.0  # Approximate

        assert marco.rank < diego.rank < rahul.rank


class TestEdgeCases:
    """Test edge cases that could break the engine."""

    def test_empty_players(self, engine):
        result = engine.rank_players([], {"passing": 1.0}, method="min_max")
        assert result == []

    def test_missing_stat_values(self, engine):
        """Players with missing stats should get 0 for that stat."""
        players = [
            {"player_id": 1, "name": "A", "passes_completed_pct": 90},
            {"player_id": 2, "name": "B"},  # No stats at all
        ]
        weights = {"passing": 1.0}
        normalised_weights, _ = engine.validate_weights(weights)
        scored = engine.rank_players(players, normalised_weights, method="min_max")
        assert len(scored) == 2
        assert scored[0].name == "A"

    def test_single_player(self, engine):
        """One player should get score 50 (all normalised values = 50)."""
        players = [
            {"player_id": 1, "name": "Solo", "passes_completed_pct": 85,
             "age": 25, "market_value_eur": 10_000_000},
        ]
        weights = {"passing": 0.5, "age": 0.5}
        normalised_weights, _ = engine.validate_weights(weights)
        scored = engine.rank_players(players, normalised_weights, method="min_max")
        assert len(scored) == 1
        assert scored[0].rank == 1

    def test_score_breakdown_present(self, engine, sample_players):
        """Every scored player should have a score breakdown."""
        weights = {"passing": 0.5, "age": 0.5}
        normalised_weights, _ = engine.validate_weights(weights)
        scored = engine.rank_players(sample_players, normalised_weights)

        for player in scored:
            assert len(player.contributions) == 2
            assert all(c.stat_name in ["passing", "age"] for c in player.contributions)


class TestStatRegistry:
    """Test the stat registry."""

    def test_all_stats_registered(self, registry):
        names = registry.list_names()
        assert "passing" in names
        assert "goals_per_90" in names
        assert "age" in names
        assert "value" in names
        assert "tackles" in names

    def test_unknown_stat_rejected(self, registry):
        assert not registry.validate_stat_name("invented_stat")

    def test_position_filtering(self, registry):
        midfielder_stats = registry.get_for_position("midfielder")
        assert "passing" in midfielder_stats
        assert "tackles" in midfielder_stats

    def test_stat_direction(self, registry):
        age_stat = registry.get("age")
        assert age_stat.direction == "lower"

        goals_stat = registry.get("goals_per_90")
        assert goals_stat.direction == "higher"
