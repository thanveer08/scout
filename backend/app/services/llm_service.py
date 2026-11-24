"""
LLM Service — Gemini API integration for natural language scouting.

Two core functions:
  1. parse_scouting_request(): Convert plain English into structured filters + weights.
  2. generate_report(): Turn scoring results into a readable scouting report.

WHY Gemini API?
  - Supports structured JSON output (critical for reliable parsing).
  - Good at following system prompts with strict output schemas.
  - Cost-effective for a student project.

WHY NOT do everything with the LLM?
  - The LLM is great at understanding language and explaining results.
  - It should NOT compute rankings or invent stats — that's for the scoring engine.
  - Separation keeps the system testable and prevents hallucination in numbers.

SAFETY:
  - LLM output is ALWAYS validated by Pydantic before reaching the database.
  - The LLM never sees API keys, passwords, or private user data.
  - Unknown stat names from LLM output are rejected by the stat registry.
"""

from __future__ import annotations
import json
import os
from typing import Optional
from app.config import get_settings


# --- Prompt Templates ---

PARSE_REQUEST_PROMPT = """You are an AI assistant for a football scouting platform called AI Scout.

Your job is to convert a user's natural language scouting request into structured JSON that the ranking engine can use.

Available stat names (use ONLY these):
{available_stats}

Available position groups: goalkeeper, defender, midfielder, forward

Output STRICT JSON with this schema:
{{
    "filters": {{
        "position_group": "string or null",
        "min_age": "int or null",
        "max_age": "int or null",
        "min_minutes": "int or null",
        "max_market_value": "float or null",
        "min_market_value": "float or null",
        "league": "string or null",
        "season": "2025-2026"
    }},
    "weights": {{
        "stat_name": "float (0-1, relative importance)"
    }},
    "top": "int (default 15)",
    "normalisation_method": "min_max",
    "interpretation": "Brief explanation of how you interpreted the request"
}}

Rules:
- Only use stat names from the available list above.
- Weights should reflect the user's priorities.
- If the user mentions budget, set max_market_value.
- If the user mentions youth/young, set appropriate age filters.
- If the user mentions a position, set position_group.
- Set min_minutes to at least 450 unless the user says otherwise.
- If something is unclear, make a reasonable assumption and explain in "interpretation".
- NEVER invent stat names not in the list.
- Convert monetary values: "€20M" = 20000000, "€5 million" = 5000000.

User request: {user_request}
"""

REPORT_PROMPT = """You are a football scouting analyst writing a report for AI Scout.

Write a clear, evidence-based scouting report based on the ranking results below.
Use ONLY the data provided. Do NOT invent statistics, opinions, or facts not in the data.

Search criteria:
{criteria}

Top ranked players:
{results}

Write a professional scouting report that includes:
1. A brief summary of the search criteria and what was looked for.
2. For each of the top 3-5 players:
   - Why they ranked well (reference specific stats and scores).
   - Notable strengths based on the score breakdown.
   - Any limitations or gaps in the data.
3. A comparison of the top candidates — trade-offs between them.
4. A clear caveat that this is statistical analysis only — human scouting (watching matches, assessing personality, injury history, tactical fit) is still essential.

Rules:
- Every claim must be traceable to the provided data.
- If a stat is missing for a player, say so — do not guess.
- Do NOT claim a player is "the best" or will "definitely succeed".
- Use phrases like "the data suggests", "statistically", "based on the available metrics".
- Keep the tone professional but accessible.
"""


class LLMService:
    """
    Handles all LLM interactions using Google Gemini API.
    Falls back to a template-based approach if no API key is configured.
    """

    def __init__(self):
        self.settings = get_settings()
        self.api_key = os.environ.get("GEMINI_API_KEY") or self.settings.gemini_api_key
        self.model_name = "gemini-2.0-flash"
        self._client = None

    @property
    def is_available(self) -> bool:
        """Check if LLM service is configured and available."""
        current_key = os.environ.get("GEMINI_API_KEY") or self.api_key
        return bool(current_key and current_key.strip() and current_key != "your-gemini-api-key-here")

    def update_credentials(self, api_key: str, model_name: str = "gemini-2.0-flash") -> bool:
        """Update API key dynamically in memory and persist to .env."""
        api_key = api_key.strip()
        if not api_key:
            return False
        self.api_key = api_key
        self.model_name = model_name
        self._client = None
        os.environ["GEMINI_API_KEY"] = api_key

        # Persist to .env in backend directory
        try:
            env_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".env"))
            lines = []
            if os.path.exists(env_path):
                with open(env_path, "r", encoding="utf-8") as f:
                    for line in f:
                        if line.startswith("GEMINI_API_KEY="):
                            continue
                        lines.append(line.rstrip("\r\n"))
            lines.append(f"GEMINI_API_KEY={api_key}")
            with open(env_path, "w", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
        except Exception as e:
            print(f"Warning: could not write to .env: {e}")

        client = self._get_client()
        return client is not None

    def _get_client(self):
        """Lazy-init the Gemini client with fallback models."""
        active_key = os.environ.get("GEMINI_API_KEY") or self.api_key
        if not active_key or active_key == "your-gemini-api-key-here":
            return None

        if self._client is None:
            try:
                import google.generativeai as genai
                genai.configure(api_key=active_key)
                self._client = genai.GenerativeModel(self.model_name)
            except Exception as e:
                print(f"Failed to initialize Gemini with {self.model_name}: {e}. Retrying with gemini-1.5-flash...")
                try:
                    import google.generativeai as genai
                    genai.configure(api_key=active_key)
                    self.model_name = "gemini-1.5-flash"
                    self._client = genai.GenerativeModel(self.model_name)
                except Exception as ex:
                    print(f"Fallback to gemini-1.5-flash failed: {ex}")
                    self._client = None
        return self._client

    async def parse_scouting_request(
        self,
        user_request: str,
        available_stats: list[str],
    ) -> dict:
        """
        Convert natural language scouting request to structured JSON.

        Falls back to keyword-based parsing if LLM is unavailable.
        """
        if not self.is_available:
            return self._fallback_parse(user_request, available_stats)

        client = self._get_client()
        if client is None:
            return self._fallback_parse(user_request, available_stats)

        try:
            prompt = PARSE_REQUEST_PROMPT.format(
                available_stats=json.dumps(available_stats, indent=2),
                user_request=user_request,
            )

            response = client.generate_content(prompt)
            text = response.text.strip()

            # Extract JSON from response (handle markdown code blocks)
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            elif "```" in text:
                text = text.split("```")[1].split("```")[0].strip()

            parsed = json.loads(text)
            return {
                "success": True,
                "data": parsed,
                "source": "gemini",
            }

        except Exception as e:
            # Fallback on any error
            fallback = self._fallback_parse(user_request, available_stats)
            fallback["llm_error"] = str(e)
            return fallback

    async def generate_report(
        self,
        criteria: dict,
        results: list[dict],
    ) -> dict:
        """
        Generate a scouting report from ranking results.

        Falls back to a template-based report if LLM is unavailable.
        """
        if not self.is_available:
            return self._fallback_report(criteria, results)

        client = self._get_client()
        if client is None:
            return self._fallback_report(criteria, results)

        try:
            prompt = REPORT_PROMPT.format(
                criteria=json.dumps(criteria, indent=2, default=str),
                results=json.dumps(results[:5], indent=2, default=str),
            )

            response = client.generate_content(prompt)
            return {
                "success": True,
                "report": response.text.strip(),
                "source": "gemini",
                "model": self.model_name,
            }

        except Exception as e:
            fallback = self._fallback_report(criteria, results)
            fallback["llm_error"] = str(e)
            return fallback

    # ------------------------------------------------------------------
    # Fallback methods (no LLM required)
    # ------------------------------------------------------------------

    def _fallback_parse(self, request: str, available_stats: list[str]) -> dict:
        """
        Simple keyword-based parsing when LLM is not available.
        Maps common football terms to stat names.
        """
        request_lower = request.lower()

        keyword_map = {
            "pass": "passing", "passing": "passing",
            "goal": "goals_per_90", "scoring": "goals_per_90", "goals": "goals_per_90",
            "assist": "assists_per_90", "assists": "assists_per_90",
            "defend": "tackles", "defensive": "tackles", "tackle": "tackles",
            "intercept": "interceptions", "interceptions": "interceptions",
            "dribbl": "dribbles", "dribbling": "dribbles",
            "progressive": "progressive_passing", "ball progression": "progressive_passing",
            "carry": "progressive_carries", "carries": "progressive_carries",
            "aerial": "aerial", "header": "aerial",
            "cross": "crosses", "crossing": "crosses",
            "young": "age", "youth": "age",
            "cheap": "value", "affordable": "value", "budget": "value",
            "key pass": "key_passes", "creative": "key_passes", "chance creation": "key_passes",
            "xg": "xg_per_90", "expected goal": "xg_per_90",
            "xa": "xa_per_90", "expected assist": "xa_per_90",
            "shot": "shot_accuracy", "shooting": "shot_accuracy",
            "discipline": "discipline",
        }

        weights = {}
        for keyword, stat in keyword_map.items():
            if keyword in request_lower and stat in available_stats:
                weights[stat] = weights.get(stat, 0) + 0.2

        # Default weights if nothing matched
        if not weights:
            weights = {"goals_per_90": 0.3, "assists_per_90": 0.3, "passing": 0.2, "minutes": 0.2}

        # Normalise
        total = sum(weights.values())
        weights = {k: round(v / total, 2) for k, v in weights.items()}

        # Extract filters from text
        filters = {"season": "2025-2026", "min_minutes": 450}

        # Age patterns
        import re
        age_match = re.search(r'aged?\s+(\d+)\s*[-–to]+\s*(\d+)', request_lower)
        if age_match:
            filters["min_age"] = int(age_match.group(1))
            filters["max_age"] = int(age_match.group(2))
        elif "young" in request_lower or "youth" in request_lower:
            filters["max_age"] = 24

        # Value patterns
        value_match = re.search(r'[€$£]\s*(\d+)\s*(m|million)', request_lower)
        if value_match:
            filters["max_market_value"] = float(value_match.group(1)) * 1_000_000

        # Position
        for pos in ["midfielder", "forward", "defender", "goalkeeper"]:
            if pos in request_lower:
                filters["position_group"] = pos
                break

        return {
            "success": True,
            "data": {
                "filters": filters,
                "weights": weights,
                "top": 15,
                "normalisation_method": "min_max",
                "interpretation": f"Keyword-based parsing (LLM unavailable). Detected: {', '.join(weights.keys())}",
            },
            "source": "fallback_keywords",
        }

    def _fallback_report(self, criteria: dict, results: list[dict]) -> dict:
        """Generate a template-based report without LLM."""
        if not results:
            return {
                "success": True,
                "report": "No players matched the given criteria.",
                "source": "fallback_template",
            }

        lines = ["# Scouting Report\n"]
        lines.append(f"**Search Criteria:** {json.dumps(criteria.get('filters', {}), default=str)}\n")
        lines.append(f"**Weights:** {json.dumps(criteria.get('weights', {}))}\n")
        lines.append(f"**Total Eligible Players:** {len(results)}\n")
        lines.append("---\n")

        for i, player in enumerate(results[:5], 1):
            lines.append(f"## {i}. {player.get('name', 'Unknown')} (Score: {player.get('total_score', 0)})\n")
            lines.append(f"- **Age:** {player.get('age', 'N/A')}")
            lines.append(f"- **Position:** {player.get('position', 'N/A')}")
            lines.append(f"- **Club:** {player.get('current_club_name', 'N/A')}")
            value = player.get('market_value_eur')
            if value:
                lines.append(f"- **Market Value:** €{value:,.0f}")
            lines.append(f"- **Data Coverage:** {player.get('data_coverage', 0) * 100:.0f}%\n")

            contribs = player.get("contributions", [])
            if contribs:
                lines.append("**Score Breakdown:**\n")
                for c in contribs:
                    raw = f"{c['raw_value']:.2f}" if c.get('raw_value') is not None else "N/A"
                    lines.append(
                        f"  - {c['stat_name']}: raw={raw}, "
                        f"normalised={c['normalised_value']:.1f}, "
                        f"weighted={c['weighted_score']:.1f}"
                    )
            lines.append("")

        lines.append("---\n")
        lines.append(
            "> **Disclaimer:** This report is based solely on statistical analysis. "
            "Human scouting — watching matches, assessing personality, injury history, "
            "and tactical fit — remains essential for any recruitment decision."
        )

        return {
            "success": True,
            "report": "\n".join(lines),
            "source": "fallback_template",
        }


# Singleton
_llm_instance: Optional[LLMService] = None


def get_llm_service() -> LLMService:
    global _llm_instance
    if _llm_instance is None:
        _llm_instance = LLMService()
    return _llm_instance
