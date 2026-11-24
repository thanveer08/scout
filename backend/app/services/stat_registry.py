"""
Stat Registry — the single source of truth for every rankable metric.

Each entry defines:
  - name:           The user-facing stat identifier (e.g. "passing")
  - column:         The database column on PlayerSeasonStats
  - direction:      "higher" or "lower" (is higher better or lower better?)
  - positions:      Which position_groups this stat applies to
  - display_name:   Human-readable label
  - description:    What this metric measures

WHY a registry?
  1. Security: only whitelisted column names reach the query builder.
  2. Flexibility: adding a new stat = adding one dict entry, not touching routes.
  3. Position-awareness: prevents comparing goalkeeper stats with strikers.
  4. Documentation: the /stats endpoint can return the full registry to the UI.
"""

from dataclasses import dataclass, field
from typing import Optional


ALL_OUTFIELD = ["defender", "midfielder", "forward"]
ALL_POSITIONS = ["goalkeeper", "defender", "midfielder", "forward"]


@dataclass(frozen=True)
class StatDefinition:
    """Definition of a single rankable statistic."""
    name: str
    column: str                        # Column on PlayerSeasonStats
    direction: str                     # "higher" or "lower"
    positions: list[str]               # Applicable position_groups
    display_name: str
    description: str
    unit: str = ""
    is_per_90: bool = False
    source_table: str = "player_season_stats"  # Default source


class StatRegistry:
    """
    Stores and validates stat definitions.
    Acts as an allowlist — any stat name not in the registry is rejected.
    """

    def __init__(self):
        self._stats: dict[str, StatDefinition] = {}
        self._register_defaults()

    def _register_defaults(self):
        """Register all built-in stats."""
        defaults = [
            # --- Goals & Scoring ---
            StatDefinition(
                name="goals", column="goals", direction="higher",
                positions=ALL_OUTFIELD,
                display_name="Goals", description="Total goals scored in the season",
                unit="goals"
            ),
            StatDefinition(
                name="goals_per_90", column="goals_per_90", direction="higher",
                positions=ALL_OUTFIELD,
                display_name="Goals per 90", description="Goals scored per 90 minutes played",
                unit="per 90", is_per_90=True
            ),
            StatDefinition(
                name="assists", column="assists", direction="higher",
                positions=ALL_OUTFIELD,
                display_name="Assists", description="Total assists in the season",
                unit="assists"
            ),
            StatDefinition(
                name="assists_per_90", column="assists_per_90", direction="higher",
                positions=ALL_OUTFIELD,
                display_name="Assists per 90", description="Assists per 90 minutes played",
                unit="per 90", is_per_90=True
            ),

            # --- Expected Goals ---
            StatDefinition(
                name="xg", column="xg", direction="higher",
                positions=ALL_OUTFIELD,
                display_name="Expected Goals (xG)", description="Total expected goals based on shot quality",
                unit="xG"
            ),
            StatDefinition(
                name="xg_per_90", column="xg_per_90", direction="higher",
                positions=ALL_OUTFIELD,
                display_name="xG per 90", description="Expected goals per 90 minutes",
                unit="per 90", is_per_90=True
            ),
            StatDefinition(
                name="xa", column="xa", direction="higher",
                positions=ALL_OUTFIELD,
                display_name="Expected Assists (xA)", description="Expected assists based on pass quality",
                unit="xA"
            ),
            StatDefinition(
                name="xa_per_90", column="xa_per_90", direction="higher",
                positions=ALL_OUTFIELD,
                display_name="xA per 90", description="Expected assists per 90 minutes",
                unit="per 90", is_per_90=True
            ),

            # --- Passing ---
            StatDefinition(
                name="passing", column="passes_completed_pct", direction="higher",
                positions=ALL_POSITIONS,
                display_name="Pass Completion %", description="Percentage of attempted passes completed",
                unit="%"
            ),
            StatDefinition(
                name="key_passes", column="key_passes_per_90", direction="higher",
                positions=ALL_OUTFIELD,
                display_name="Key Passes per 90",
                description="Passes directly leading to a shot, per 90 minutes",
                unit="per 90", is_per_90=True
            ),
            StatDefinition(
                name="progressive_passing", column="progressive_passes_per_90", direction="higher",
                positions=ALL_POSITIONS,
                display_name="Progressive Passes per 90",
                description="Forward passes that move the ball significantly closer to goal, per 90 min",
                unit="per 90", is_per_90=True
            ),
            StatDefinition(
                name="through_balls", column="through_balls", direction="higher",
                positions=["midfielder", "forward"],
                display_name="Through Balls", description="Completed through balls in the season",
                unit="balls"
            ),
            StatDefinition(
                name="long_balls", column="long_balls_completed_pct", direction="higher",
                positions=ALL_POSITIONS,
                display_name="Long Balls Completed %", description="Percentage of long passes completed",
                unit="%"
            ),
            StatDefinition(
                name="crosses", column="crosses_per_90", direction="higher",
                positions=["defender", "midfielder", "forward"],
                display_name="Crosses per 90", description="Crosses delivered per 90 minutes",
                unit="per 90", is_per_90=True
            ),

            # --- Carrying / Dribbling ---
            StatDefinition(
                name="progressive_carries", column="progressive_carries_per_90", direction="higher",
                positions=ALL_OUTFIELD,
                display_name="Progressive Carries per 90",
                description="Ball carries that advance significantly towards goal, per 90 min",
                unit="per 90", is_per_90=True
            ),
            StatDefinition(
                name="dribbles", column="dribbles_completed", direction="higher",
                positions=ALL_OUTFIELD,
                display_name="Dribbles Completed", description="Successful dribbles past an opponent",
                unit="dribbles"
            ),
            StatDefinition(
                name="dribble_success", column="dribbles_completed_pct", direction="higher",
                positions=ALL_OUTFIELD,
                display_name="Dribble Success %", description="Percentage of dribble attempts completed",
                unit="%"
            ),

            # --- Defending ---
            StatDefinition(
                name="tackles", column="tackles_per_90", direction="higher",
                positions=ALL_POSITIONS,
                display_name="Tackles per 90", description="Tackles made per 90 minutes",
                unit="per 90", is_per_90=True
            ),
            StatDefinition(
                name="interceptions", column="interceptions_per_90", direction="higher",
                positions=ALL_POSITIONS,
                display_name="Interceptions per 90", description="Interceptions per 90 minutes",
                unit="per 90", is_per_90=True
            ),
            StatDefinition(
                name="aerial", column="aerial_duels_won_pct", direction="higher",
                positions=["defender", "midfielder", "forward"],
                display_name="Aerial Duels Won %", description="Percentage of aerial duels won",
                unit="%"
            ),

            # --- Shooting ---
            StatDefinition(
                name="shot_accuracy", column="shots_on_target_pct", direction="higher",
                positions=ALL_OUTFIELD,
                display_name="Shot Accuracy %",
                description="Percentage of shots that hit the target",
                unit="%"
            ),

            # --- Profile / Value (from Player or Valuation tables) ---
            StatDefinition(
                name="age", column="age", direction="lower",
                positions=ALL_POSITIONS,
                display_name="Age", description="Player age (lower = younger = better for youth scouting)",
                unit="years", source_table="players"
            ),
            StatDefinition(
                name="value", column="market_value_eur", direction="lower",
                positions=ALL_POSITIONS,
                display_name="Market Value",
                description="Current market value in EUR (lower = more affordable)",
                unit="EUR", source_table="player_valuations"
            ),

            # --- Discipline (lower is better) ---
            StatDefinition(
                name="discipline", column="yellow_cards", direction="lower",
                positions=ALL_POSITIONS,
                display_name="Yellow Cards",
                description="Yellow cards received (fewer = more disciplined)",
                unit="cards"
            ),

            # --- Minutes (higher = more experience) ---
            StatDefinition(
                name="minutes", column="minutes_played", direction="higher",
                positions=ALL_POSITIONS,
                display_name="Minutes Played",
                description="Total minutes played in the season",
                unit="minutes"
            ),
        ]

        for stat in defaults:
            self._stats[stat.name] = stat

    def get(self, name: str) -> Optional[StatDefinition]:
        """Get a stat definition by name. Returns None if not found."""
        return self._stats.get(name)

    def validate_stat_name(self, name: str) -> bool:
        """Check if a stat name is in the registry (allowlist check)."""
        return name in self._stats

    def validate_for_position(self, name: str, position_group: str) -> bool:
        """Check if a stat applies to the given position group."""
        stat = self._stats.get(name)
        if stat is None:
            return False
        return position_group in stat.positions

    def get_all(self) -> dict[str, StatDefinition]:
        """Return all registered stats."""
        return dict(self._stats)

    def get_for_position(self, position_group: str) -> dict[str, StatDefinition]:
        """Return only stats applicable to the given position group."""
        return {
            name: stat for name, stat in self._stats.items()
            if position_group in stat.positions
        }

    def list_names(self) -> list[str]:
        """Return all registered stat names."""
        return list(self._stats.keys())

    def to_api_response(self) -> list[dict]:
        """Format registry for the /stats API endpoint."""
        return [
            {
                "name": s.name,
                "display_name": s.display_name,
                "description": s.description,
                "direction": s.direction,
                "unit": s.unit,
                "applicable_positions": s.positions,
                "is_per_90": s.is_per_90,
            }
            for s in self._stats.values()
        ]


# ---------- Singleton ----------
_registry_instance: Optional[StatRegistry] = None


def get_stat_registry() -> StatRegistry:
    """Return the singleton StatRegistry instance."""
    global _registry_instance
    if _registry_instance is None:
        _registry_instance = StatRegistry()
    return _registry_instance
