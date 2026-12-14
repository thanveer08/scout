"""
LLM Service — Google Gemini API integration for Bananas natural language scouting.

Two core functions:
  1. parse_scouting_request(): Convert plain English into structured filters + weights.
  2. generate_report(): Turn scoring results into a readable scouting report.

Implementation Notes:
  - Uses async httpx REST calls directly to Google Generative Language API (no deprecated SDK warnings).
  - Applies strict timeouts and multi-model cascade (gemini-3.6-flash -> gemini-3.8-flash -> gemini-flash-latest)
    so the UI NEVER hangs on "Scouting In Progress...".
  - Falls back immediately to an enhanced Domain-Specific Football Parser if Gemini is slow/unavailable.
"""

from __future__ import annotations
import json
import os
import re
from typing import Optional
import httpx
from app.config import get_settings


# --- Prompt Templates ---

PARSE_REQUEST_PROMPT = """You are an AI assistant for a football scouting platform called Bananas.

Your job is to convert a user's natural language scouting request into structured JSON that the ranking engine can use.

Available stat names (use ONLY these exact strings):
{available_stats}

Available position groups (use ONLY one of these or null): goalkeeper, defender, midfielder, forward

Output STRICT JSON with this exact schema:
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
        "stat_name": 0.5
    }},
    "top": 15,
    "normalisation_method": "min_max",
    "interpretation": "Brief 1-sentence explanation of how you interpreted the request"
}}

Rules:
- Only use stat names from the available list above.
- Weights MUST be JSON numbers (e.g. 0.4, 0.3), NEVER strings.
- Position mapping: striker/winger/attacker/cf/lw/rw -> "forward"; centre-back/cb/fullback/lb/rb -> "defender"; cdm/cm/cam/playmaker -> "midfielder"; keeper/gk -> "goalkeeper".
- If the user mentions budget (e.g. "under €20M", "<20M"), set max_market_value in euros (20000000).
- If the user mentions "young", "youth", "U23", "under 25", set appropriate max_age.
- Set min_minutes to 450 unless the user specifies otherwise.
- Return pure JSON only.

User request: {user_request}
"""

REPORT_PROMPT = """You are a senior football scouting analyst writing a report for Bananas.

Write a clear, evidence-based scouting report based on the ranking results below.
Use ONLY the data provided. Do NOT invent statistics, opinions, or facts not in the data.

Search criteria:
{criteria}

Top ranked players:
{results}

Write a professional Markdown scouting report that includes:
1. A brief summary of the search criteria and what was looked for.
2. For each of the top 3-5 players:
   - Why they ranked well (reference specific stats and scores from contributions).
   - Notable strengths based on the score breakdown.
   - Any limitations or gaps in the data.
3. A brief comparison of the top candidates — trade-offs between them.
4. A clear caveat that this is statistical analysis only — human scouting (watching matches, assessing personality, injury history, tactical fit) remains essential.

Rules:
- Every claim must be traceable to the provided data.
- Do NOT claim a player is "the best" or will "definitely succeed".
- Keep the tone insightful, concise, and scannable with bullet points.
"""


class LLMService:
    """
    Handles all LLM interactions using Google Gemini REST API via async httpx.
    Falls back seamlessly to a deterministic football parser/template if unreachable.
    """

    DEFAULT_MODEL = "gemini-3.6-flash"
    CANDIDATE_MODELS = [
        "gemini-3.6-flash",
        "gemini-3.8-flash",
        "gemini-3.7-flash",
        "gemini-2.5-flash",
        "gemini-flash-latest",
    ]

    def __init__(self):
        self.settings = get_settings()
        self.api_key = os.environ.get("GEMINI_API_KEY") or self.settings.gemini_api_key
        self.model_name = self.DEFAULT_MODEL

    @property
    def is_available(self) -> bool:
        """Check if an API key is configured."""
        current_key = os.environ.get("GEMINI_API_KEY") or self.api_key
        return bool(
            current_key
            and current_key.strip()
            and current_key.strip() != "your-gemini-api-key-here"
        )

    def _active_key(self) -> Optional[str]:
        key = os.environ.get("GEMINI_API_KEY") or self.api_key
        if not key or not key.strip() or key.strip() == "your-gemini-api-key-here":
            return None
        return key.strip()

    def update_credentials(self, api_key: str, model_name: str = DEFAULT_MODEL) -> bool:
        """Update API key dynamically in memory and persist to .env."""
        api_key = api_key.strip()
        if not api_key:
            return False
        self.api_key = api_key
        self.model_name = model_name or self.DEFAULT_MODEL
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

        return True

    async def _call_gemini(
        self,
        prompt: str,
        json_mode: bool = False,
        timeout_sec: float = 5.5,
    ) -> tuple[Optional[str], Optional[str]]:
        """
        Call Gemini REST API asynchronously with model cascade and strict timeout.
        Returns (response_text, error_message).
        """
        api_key = self._active_key()
        if not api_key:
            return None, "No API key configured"

        models_to_try = [self.model_name] + [m for m in self.CANDIDATE_MODELS if m != self.model_name]
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
        }
        if json_mode:
            payload["generationConfig"] = {"responseMimeType": "application/json"}

        last_err = None
        async with httpx.AsyncClient(timeout=timeout_sec) as client:
            for candidate in models_to_try[:2]:
                url = (
                    f"https://generativelanguage.googleapis.com/v1beta/models/"
                    f"{candidate}:generateContent?key={api_key}"
                )
                try:
                    resp = await client.post(url, json=payload)
                    if resp.status_code == 200:
                        data = resp.json()
                        parts = (
                            data.get("candidates", [{}])[0]
                            .get("content", {})
                            .get("parts", [])
                        )
                        text = "".join(p.get("text", "") for p in parts).strip()
                        if text:
                            self.model_name = candidate
                            return text, None
                        last_err = f"Empty response from {candidate}"
                    else:
                        last_err = f"{candidate} HTTP {resp.status_code}: {resp.text[:160]}"
                        if resp.status_code in (429, 503):
                            break
                except httpx.TimeoutException as e:
                    last_err = f"{candidate} timeout: {e}"
                    break
                except Exception as e:
                    last_err = f"{candidate} error: {e}"
                    continue

        return None, last_err

    async def parse_scouting_request(
        self,
        user_request: str,
        available_stats: list[str],
    ) -> dict:
        """
        Convert natural language scouting request to structured JSON.
        Falls back immediately to enhanced football parser if Gemini fails or times out.
        """
        if not self.is_available:
            return self._fallback_parse(user_request, available_stats)

        prompt = PARSE_REQUEST_PROMPT.format(
            available_stats=json.dumps(available_stats),
            user_request=user_request,
        )

        text, err = await self._call_gemini(prompt, json_mode=True, timeout_sec=4.0)
        if text:
            try:
                if "```json" in text:
                    text = text.split("```json")[1].split("```")[0].strip()
                elif "```" in text:
                    text = text.split("```")[1].split("```")[0].strip()

                parsed = json.loads(text)
                if not isinstance(parsed, dict):
                    raise ValueError("Gemini output was not a JSON object")

                # Sanitize filters & weights defensively
                if not isinstance(parsed.get("filters"), dict):
                    parsed["filters"] = {}
                if not isinstance(parsed.get("weights"), dict):
                    parsed["weights"] = {}

                return {
                    "success": True,
                    "data": parsed,
                    "source": "gemini",
                    "model": self.model_name,
                }
            except Exception as parse_exc:
                err = f"JSON parse error: {parse_exc}"

        fallback = self._fallback_parse(user_request, available_stats)
        if err:
            fallback["llm_error"] = err
        return fallback

    async def generate_report(
        self,
        criteria: dict,
        results: list[dict],
    ) -> dict:
        """
        Generate a scouting report from ranking results.
        Falls back to structured template report if Gemini is unavailable.
        """
        if not self.is_available:
            return self._fallback_report(criteria, results)

        prompt = REPORT_PROMPT.format(
            criteria=json.dumps(criteria, indent=2, default=str),
            results=json.dumps(results[:5], indent=2, default=str),
        )

        text, err = await self._call_gemini(prompt, json_mode=False, timeout_sec=7.0)
        if text:
            return {
                "success": True,
                "report": text,
                "source": "gemini",
                "model": self.model_name,
            }

        fallback = self._fallback_report(criteria, results)
        if err:
            fallback["llm_error"] = err
        return fallback

    # ------------------------------------------------------------------
    # Enhanced Fallback Methods (instant, deterministic, zero-hang)
    # ------------------------------------------------------------------

    def _fallback_parse(self, request: str, available_stats: list[str]) -> dict:
        """
        Smart domain-specific keyword & regex parser for football scouting queries.
        """
        request_lower = request.lower()

        keyword_map = {
            "pass": "passing", "passing": "passing", "ball retention": "passing",
            "goal": "goals_per_90", "scoring": "goals_per_90", "goals": "goals_per_90", "clinical": "goals_per_90",
            "assist": "assists_per_90", "assists": "assists_per_90", "playmaker": "key_passes",
            "defend": "tackles", "defensive": "tackles", "tackle": "tackles", "pressing": "tackles",
            "intercept": "interceptions", "interceptions": "interceptions",
            "dribbl": "dribbles", "dribbling": "dribbles", "winger": "dribbles",
            "progressive": "progressive_passing", "progression": "progressive_passing", "ball progression": "progressive_passing",
            "carry": "progressive_carries", "carries": "progressive_carries",
            "aerial": "aerial", "header": "aerial", "commanding": "aerial",
            "cross": "crosses", "crossing": "crosses",
            "young": "age", "youth": "age", "wonderkid": "age", "u23": "age", "u21": "age",
            "cheap": "value", "affordable": "value", "budget": "value", "bargain": "value",
            "key pass": "key_passes", "creative": "key_passes", "chance creation": "key_passes",
            "xg": "xg_per_90", "expected goal": "xg_per_90",
            "xa": "xa_per_90", "expected assist": "xa_per_90",
            "shot": "shot_accuracy", "shooting": "shot_accuracy", "finishing": "shot_accuracy",
            "discipline": "discipline", "disciplined": "discipline",
        }

        weights = {}
        for keyword, stat in keyword_map.items():
            if keyword in request_lower and stat in available_stats:
                weights[stat] = weights.get(stat, 0) + 0.25

        if not weights:
            weights = {"goals_per_90": 0.3, "assists_per_90": 0.3, "passing": 0.2, "minutes": 0.2}

        total = sum(weights.values())
        weights = {k: round(v / total, 2) for k, v in weights.items()}

        filters: dict = {"season": "2025-2026", "min_minutes": 450}

        # Age patterns: "aged 20-24", "under 25", "u23", "< 23"
        age_range = re.search(r'aged?\s*(\d+)\s*[-–to]+\s*(\d+)', request_lower)
        under_age = re.search(r'(?:under|below|younger than|<|u)\s*(\d{2})\b', request_lower)
        if age_range:
            filters["min_age"] = int(age_range.group(1))
            filters["max_age"] = int(age_range.group(2))
        elif under_age:
            filters["max_age"] = int(under_age.group(1))
        elif any(k in request_lower for k in ("young", "youth", "wonderkid", "prospect")):
            filters["max_age"] = 24

        # Value patterns: "under €20M", "€20M", "<20 million"
        value_match = re.search(r'(?:€|\$|£|under\s+|below\s+|<\s*)(\d+(?:\.\d+)?)\s*(m|million)\b', request_lower)
        if value_match:
            filters["max_market_value"] = float(value_match.group(1)) * 1_000_000

        # Position aliases
        position_aliases = {
            "goalkeeper": ["goalkeeper", "keeper", "gk", "shot stopper"],
            "defender": ["defender", "centre-back", "center-back", "centre back", "center back", "cb", "fullback", "full-back", "left back", "right back"],
            "midfielder": ["midfielder", "midfield", "playmaker", "defensive midfielder", "box-to-box", "cdm", "cm", "cam"],
            "forward": ["forward", "striker", "winger", "attacker", "centre-forward", "center-forward", "st", "lw", "rw"],
        }
        for pos_group, aliases in position_aliases.items():
            if any(re.search(rf'\b{re.escape(a)}\b', request_lower) for a in aliases):
                filters["position_group"] = pos_group
                break

        pos_label = filters.get("position_group", "all positions")
        return {
            "success": True,
            "data": {
                "filters": filters,
                "weights": weights,
                "top": 15,
                "normalisation_method": "min_max",
                "interpretation": (
                    f"Domain-Specific Football Parser targeted {pos_label} "
                    f"weighted across: {', '.join(weights.keys())}."
                ),
            },
            "source": "fallback_keywords",
        }

    def _fallback_report(self, criteria: dict, results: list[dict]) -> dict:
        """Generate a clean Markdown template-based report without LLM."""
        if not results:
            return {
                "success": True,
                "report": "No players matched the given criteria.",
                "source": "fallback_template",
            }

        lines = ["# Bananas Scouting Intelligence Report\n"]
        lines.append(f"**Search Criteria:** `{json.dumps(criteria.get('filters', {}), default=str)}`\n")
        lines.append(f"**Weights:** `{json.dumps(criteria.get('weights', {}))}`\n")
        lines.append(f"**Top Candidates Evaluated:** {len(results)}\n")
        lines.append("---\n")

        for i, player in enumerate(results[:5], 1):
            lines.append(f"## {i}. {player.get('name', 'Unknown')} — Score: {player.get('total_score', 0)}\n")
            lines.append(f"- **Age:** {player.get('age', 'N/A')} | **Position:** {player.get('position', 'N/A')} | **Club:** {player.get('current_club_name', 'N/A')}")
            value = player.get('market_value_eur')
            if value:
                lines.append(f"- **Market Value:** €{value:,.0f}")
            lines.append(f"- **Data Coverage:** {player.get('data_coverage', 0) * 100:.0f}%")

            contribs = player.get("contributions", [])
            if contribs:
                lines.append("- **Key Contributions:**")
                for c in contribs[:5]:
                    raw = f"{c['raw_value']:.2f}" if c.get('raw_value') is not None else "N/A"
                    lines.append(
                        f"  - `{c['stat_name']}`: raw `{raw}` → normalised **{c['normalised_value']:.1f}/100** (weighted **+{c['weighted_score']:.1f}**)"
                    )
            lines.append("")

        lines.append("---\n")
        lines.append(
            "> **Disclaimer:** This report is based strictly on statistical analysis. "
            "Human scouting — watching matches, assessing mentality, injury history, "
            "and tactical fit — remains essential for final recruitment decisions."
        )

        return {
            "success": True,
            "report": "\n".join(lines),
            "source": "fallback_template",
        }


# Singleton
_llm_service: Optional[LLMService] = None


def get_llm_service() -> LLMService:
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service
