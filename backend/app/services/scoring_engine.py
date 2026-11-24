"""
Scoring Engine — the deterministic, testable core of AI Scout.

Responsibilities:
  1. Validate requested stats against the StatRegistry (allowlist).
  2. Normalise stat values using min-max or percentile-rank.
  3. Flip stats where lower is better so higher normalised = always better.
  4. Apply user-defined weights and compute a weighted total score.
  5. Return a per-stat breakdown for explainability.

This module contains NO web code, NO database queries, and NO AI calls.
It operates on plain Python data structures so it can be unit-tested
independently of FastAPI, SQLAlchemy, or any external service.

WHY keep it pure?
  - Testability: the worked example from the project doc becomes a pytest.
  - Separation of concerns: routes handle HTTP, engine handles math.
  - Portability: can be reused in CLI tools, notebooks, or batch jobs.
"""

from __future__ import annotations
import math
from dataclasses import dataclass
from typing import Optional
from app.services.stat_registry import StatRegistry, StatDefinition


@dataclass
class StatContribution:
    """How one stat contributed to a player's final score."""
    stat_name: str
    raw_value: Optional[float]
    normalised_value: float  # 0-100 after normalisation and direction flip
    weight: float            # Normalised weight (sums to 1.0)
    weighted_score: float    # normalised_value * weight
    direction: str           # "higher" or "lower"


@dataclass
class ScoredPlayer:
    """A player with their total score and per-stat breakdown."""
    player_id: int
    name: str
    age: Optional[int]
    position: Optional[str]
    position_group: Optional[str]
    current_club_name: Optional[str]
    market_value_eur: Optional[float]
    total_score: float
    rank: int
    contributions: list[StatContribution]
    data_coverage: float  # fraction of requested stats with non-null data
    image_url: Optional[str] = None


class ScoringEngine:
    """
    Stateless scoring engine.
    All state (players, weights) is passed per call.
    """

    def __init__(self, registry: StatRegistry):
        self.registry = registry

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def validate_weights(
        self,
        weights: dict[str, float],
        position_group: Optional[str] = None,
    ) -> tuple[dict[str, float], list[str]]:
        """
        Validate and normalise weights.

        Returns:
            (normalised_weights, warnings)

        Raises:
            ValueError if any stat name is unknown.
        """
        warnings: list[str] = []
        valid_weights: dict[str, float] = {}

        for stat_name, weight in weights.items():
            # --- Allowlist check ---
            if not self.registry.validate_stat_name(stat_name):
                raise ValueError(
                    f"Unknown stat '{stat_name}'. "
                    f"Valid stats: {self.registry.list_names()}"
                )

            # --- Position check ---
            if position_group and not self.registry.validate_for_position(stat_name, position_group):
                warnings.append(
                    f"Stat '{stat_name}' is not typically used for {position_group}s — "
                    f"included anyway, but results may be less meaningful."
                )

            if weight > 0:
                valid_weights[stat_name] = weight

        if not valid_weights:
            raise ValueError("At least one weight must be positive.")

        # --- Normalise weights to sum to 1.0 ---
        total = sum(valid_weights.values())
        normalised = {k: v / total for k, v in valid_weights.items()}

        return normalised, warnings

    def rank_players(
        self,
        players: list[dict],
        weights: dict[str, float],
        method: str = "min_max",
        position_group: Optional[str] = None,
    ) -> list[ScoredPlayer]:
        """
        Score and rank players.

        Args:
            players:    List of dicts with player data + stat values.
                        Each dict must have: player_id, name, and stat columns.
            weights:    Already-normalised weights (stat_name -> weight, summing to 1.0).
            method:     "min_max" or "percentile".
            position_group: Optional position filter for stat validation.

        Returns:
            List of ScoredPlayer sorted by total_score descending.
        """
        if not players:
            return []

        stat_names = list(weights.keys())

        # --- Step 1: Extract raw values per stat ---
        raw_values: dict[str, list[Optional[float]]] = {}
        for stat_name in stat_names:
            stat_def = self.registry.get(stat_name)
            if stat_def is None:
                continue
            column = stat_def.column
            raw_values[stat_name] = [
                self._get_stat_value(p, stat_name, stat_def) for p in players
            ]

        # --- Step 2: Normalise each stat ---
        normalised_values: dict[str, list[float]] = {}
        for stat_name in stat_names:
            stat_def = self.registry.get(stat_name)
            if stat_def is None:
                continue
            raws = raw_values[stat_name]

            if method == "percentile":
                normed = self._normalise_percentile(raws)
            else:
                normed = self._normalise_min_max(raws)

            # Flip if lower is better
            if stat_def.direction == "lower":
                normed = [100.0 - v for v in normed]

            normalised_values[stat_name] = normed

        # --- Step 3: Compute weighted scores ---
        scored: list[ScoredPlayer] = []
        for i, player in enumerate(players):
            contributions: list[StatContribution] = []
            total_score = 0.0
            stats_with_data = 0

            for stat_name in stat_names:
                stat_def = self.registry.get(stat_name)
                if stat_def is None:
                    continue

                raw = raw_values[stat_name][i]
                norm = normalised_values[stat_name][i]
                w = weights[stat_name]
                ws = norm * w

                if raw is not None:
                    stats_with_data += 1

                total_score += ws
                contributions.append(StatContribution(
                    stat_name=stat_name,
                    raw_value=raw,
                    normalised_value=round(norm, 2),
                    weight=round(w, 4),
                    weighted_score=round(ws, 2),
                    direction=stat_def.direction,
                ))

            data_coverage = stats_with_data / len(stat_names) if stat_names else 0.0

            scored.append(ScoredPlayer(
                player_id=player.get("player_id", 0),
                name=player.get("name", "Unknown"),
                age=player.get("age"),
                position=player.get("position"),
                position_group=player.get("position_group"),
                current_club_name=player.get("current_club_name"),
                market_value_eur=player.get("market_value_eur"),
                total_score=round(total_score, 2),
                rank=0,  # Set after sorting
                contributions=contributions,
                data_coverage=round(data_coverage, 2),
                image_url=player.get("image_url"),
            ))

        # --- Step 4: Sort and assign ranks ---
        scored.sort(key=lambda p: p.total_score, reverse=True)
        for rank, player in enumerate(scored, start=1):
            player.rank = rank

        return scored

    # ------------------------------------------------------------------
    # Normalisation Methods
    # ------------------------------------------------------------------

    @staticmethod
    def _normalise_min_max(values: list[Optional[float]]) -> list[float]:
        """
        Min-max normalisation to 0-100.

        Formula: (x - min) / (max - min) * 100

        Handles:
          - None values -> treated as 0 (after normalisation)
          - All identical values -> all get 50.0 (avoid division by zero)
        """
        non_null = [v for v in values if v is not None]

        if not non_null:
            return [0.0] * len(values)

        v_min = min(non_null)
        v_max = max(non_null)
        spread = v_max - v_min

        result: list[float] = []
        for v in values:
            if v is None:
                result.append(0.0)
            elif spread == 0:
                result.append(50.0)  # All same → middle score
            else:
                result.append((v - v_min) / spread * 100.0)

        return result

    @staticmethod
    def _normalise_percentile(values: list[Optional[float]]) -> list[float]:
        """
        Percentile-rank normalisation to 0-100.

        Formula: (number of values below x) / (total - 1) * 100

        More robust to outliers than min-max.
        A score of 85 means "better than 85% of the comparison group".
        """
        non_null_indexed = [(i, v) for i, v in enumerate(values) if v is not None]

        if not non_null_indexed:
            return [0.0] * len(values)

        n = len(non_null_indexed)
        result = [0.0] * len(values)

        if n == 1:
            result[non_null_indexed[0][0]] = 50.0
            return result

        # Sort by value
        sorted_vals = sorted(non_null_indexed, key=lambda x: x[1])

        for rank, (orig_idx, val) in enumerate(sorted_vals):
            percentile = (rank / (n - 1)) * 100.0
            result[orig_idx] = percentile

        return result

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _get_stat_value(
        self, player: dict, stat_name: str, stat_def: StatDefinition
    ) -> Optional[float]:
        """
        Extract the stat value from a player dict.
        Checks both direct column name and stat name as keys.
        """
        # Try column name first, then stat name
        val = player.get(stat_def.column)
        if val is None:
            val = player.get(stat_name)
        if val is None:
            return None
        try:
            return float(val)
        except (ValueError, TypeError):
            return None
