"""
Similarity Service — finds statistically similar players.

Uses cosine similarity on normalised, position-relevant feature vectors.

WHY cosine similarity?
  - Measures the "direction" of a player's statistical profile, not just magnitude.
  - A player who scores 10 goals and 5 assists is similar to one with 20 goals and 10 assists.
  - Works well in high-dimensional spaces.
  - Fast to compute with numpy.

WHY NOT Euclidean distance?
  - Sensitive to scale differences. A player worth €100M would dominate the distance.
  - Cosine similarity is scale-invariant — what matters is the profile shape.

WHY NOT a neural embedding?
  - Requires much more data and training.
  - Cosine similarity on hand-picked features is interpretable and sufficient.
  - Neural embeddings are a valid future enhancement once data quality improves.
"""

from __future__ import annotations
import numpy as np
from typing import Optional
from app.services.stat_registry import StatRegistry


# Features used for similarity computation — position-aware subsets
SIMILARITY_FEATURES_BY_POSITION = {
    "forward": [
        "goals_per_90", "assists_per_90", "xg_per_90", "xa_per_90",
        "shots_on_target_pct", "key_passes_per_90", "dribbles_completed",
        "progressive_carries_per_90", "aerial_duels_won_pct", "minutes_played",
    ],
    "midfielder": [
        "goals_per_90", "assists_per_90", "passes_completed_pct",
        "key_passes_per_90", "progressive_passes_per_90",
        "progressive_carries_per_90", "tackles_per_90",
        "interceptions_per_90", "dribbles_completed", "minutes_played",
    ],
    "defender": [
        "tackles_per_90", "interceptions_per_90", "aerial_duels_won_pct",
        "passes_completed_pct", "progressive_passes_per_90",
        "progressive_carries_per_90", "goals_per_90", "clearances",
        "blocks", "minutes_played",
    ],
    "goalkeeper": [
        "passes_completed_pct", "minutes_played",
    ],
}

# Default features when position is unknown
DEFAULT_SIMILARITY_FEATURES = [
    "goals_per_90", "assists_per_90", "passes_completed_pct",
    "key_passes_per_90", "tackles_per_90", "interceptions_per_90",
    "progressive_passes_per_90", "progressive_carries_per_90",
    "dribbles_completed", "minutes_played",
]


class SimilarityService:
    """Finds players with similar statistical profiles using cosine similarity."""

    def __init__(self, registry: StatRegistry):
        self.registry = registry

    def find_similar(
        self,
        target_player: dict,
        all_players: list[dict],
        position_group: Optional[str] = None,
        top_n: int = 10,
    ) -> list[dict]:
        """
        Find the most similar players to the target.

        Args:
            target_player: Dict with player stats.
            all_players: List of candidate player dicts.
            position_group: Position group for feature selection.
            top_n: Number of similar players to return.

        Returns:
            List of dicts with player info and similarity score.
        """
        pos = position_group or target_player.get("position_group", "")
        features = SIMILARITY_FEATURES_BY_POSITION.get(pos, DEFAULT_SIMILARITY_FEATURES)

        # Build feature vectors
        target_vector = self._build_vector(target_player, features)
        if target_vector is None:
            return []

        results = []
        for player in all_players:
            if player.get("player_id") == target_player.get("player_id"):
                continue  # Skip self

            candidate_vector = self._build_vector(player, features)
            if candidate_vector is None:
                continue

            similarity = self._cosine_similarity(target_vector, candidate_vector)

            # Find which features are most similar/different
            feature_comparison = self._compare_features(
                target_player, player, features
            )

            results.append({
                "player_id": player.get("player_id"),
                "name": player.get("name"),
                "age": player.get("age"),
                "position": player.get("position"),
                "position_group": player.get("position_group"),
                "current_club_name": player.get("current_club_name"),
                "market_value_eur": player.get("market_value_eur"),
                "image_url": player.get("image_url"),
                "similarity_score": round(similarity, 4),
                "similarity_percentage": round(similarity * 100, 1),
                "feature_comparison": feature_comparison,
            })

        # Sort by similarity (highest first)
        results.sort(key=lambda x: x["similarity_score"], reverse=True)
        return results[:top_n]

    def _build_vector(self, player: dict, features: list[str]) -> Optional[np.ndarray]:
        """Build a normalised feature vector for a player."""
        values = []
        for feat in features:
            val = player.get(feat)
            if val is None:
                val = 0.0
            values.append(float(val))

        vector = np.array(values, dtype=np.float64)

        # Normalise to unit length for cosine similarity
        norm = np.linalg.norm(vector)
        if norm == 0:
            return None
        return vector / norm

    @staticmethod
    def _cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
        """Compute cosine similarity between two vectors."""
        dot = np.dot(a, b)
        return float(np.clip(dot, -1.0, 1.0))

    @staticmethod
    def _compare_features(
        target: dict, candidate: dict, features: list[str]
    ) -> list[dict]:
        """Compare specific feature values between two players."""
        comparison = []
        for feat in features[:6]:  # Top 6 for readability
            t_val = target.get(feat, 0) or 0
            c_val = candidate.get(feat, 0) or 0
            comparison.append({
                "feature": feat,
                "target_value": round(float(t_val), 2),
                "candidate_value": round(float(c_val), 2),
            })
        return comparison
