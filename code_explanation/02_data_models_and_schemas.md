# Architectural Deep-Dive: Relational Models & Schema Validation

## 1. Module Overview
- **Source Files**:
  - `backend/app/models/player.py`, `backend/app/models/user.py`, `backend/app/models/profile.py`
  - `backend/app/schemas/player.py`, `backend/app/schemas/ranking.py`, `backend/app/schemas/auth.py`, `backend/app/schemas/profile.py`
- **Component Purpose**: Defines the normalised relational database schema (database layer) and validates inbound JSON requests / outbound API contracts (boundary layer).

---

## 2. What The Code Is
- **Relational Domain Entities (SQLAlchemy ORM)**:
  - `Club`: Football club entity (name, country, league division).
  - `Player`: Demographic and biometric identity (name, date of birth, nationality, position group, height, preferred foot).
  - `PlayerSeasonStats`: Normalised per-season, per-competition performance matrix (volume and rate metrics).
  - `PlayerValuation`: Time-series valuation history with market values in EUR.
  - `User`, `ScoutingProfile`, `Shortlist`: Multi-tenant user persistence, custom weight formula storage, and scouting watchlists.
- **Data Transfer Objects (Pydantic v2)**:
  - `RankRequest` & `RankFilters`: Strongly typed validation schemas preventing malicious weights and nonsensical filter values.
  - `PlayerScoreBreakdown` & `StatContribution`: Explainable response schema enforcing that every score returns its component weights and normalised factors.

---

## 3. Why The Code Works
```python
# Composite unique constraint preventing duplicate seasons per competition
__table_args__ = (
    Index("ix_pss_season", "season"),
    Index("ix_pss_competition", "competition"),
    Index("ix_pss_minutes", "minutes_played"),
    UniqueConstraint("player_id", "season", "competition", name="uq_player_season_comp"),
)
```
- **Composite Indexing Strategy**: Scouting searches filter heavily across three axes simultaneously: `position_group`, `season`, and `minutes_played`. The database creates B-Tree indexes on these columns, transforming full table scans (`O(N)`) into indexed range lookups (`O(log N)`).
- **Separation of Raw and Per-90 Metrics**:
  ```python
  minutes_played = Column(Integer, default=0)
  goals = Column(Integer, default=0)
  goals_per_90 = Column(Float, default=0.0)
  ```
  A player with 15 goals in 3,000 minutes has a rate of 0.45 goals/90. A super-sub with 3 goals in 180 minutes has a rate of 1.50 goals/90. Storing both raw volume and per-90 rates enables the platform to reward rate efficiency while filtering out sample-size noise using `min_minutes`.
- **Validation Invariants in Pydantic**:
  ```python
  @field_validator("weights")
  @classmethod
  def weights_must_be_positive(cls, v: dict[str, float]) -> dict[str, float]:
      for stat_name, weight in v.items():
          if weight < 0:
              raise ValueError(f"Weight for '{stat_name}' must be non-negative, got {weight}")
      return v
  ```
  Negative weights could invert the scoring mathematical properties or cause arithmetic underflows. Pydantic catches this at the HTTP boundary before query execution.

---

## 4. Why Not The Other Code? (Alternative Architecture Analysis)

| Alternative Approach | Why We Did Not Choose It | Technical Limitation / Risk |
| :--- | :--- | :--- |
| **A single denormalised flat table for everything** | Storing club, player, stats, and valuations in one row | Terrible data integrity. Club name changes require updating 30 player rows. Time-series valuations cannot be tracked cleanly over multiple dates. |
| **NoSQL / Document Database (MongoDB)** | JSON documents storing embedded stat arrays | Dynamic analytical queries over multiple players (e.g. "Find max passing in midfielders") require expensive aggregation pipelines rather than indexed columnar SQL queries. |
| **Allowing arbitrary JSON strings without Pydantic** | Reading `request.json()` as raw dictionary | Zero validation. If a client sends `"top": "fifty"` or `"weights": {"passing": -99}`, the backend crashes with an unhandled 500 error instead of a structured 422 HTTP validation response. |
| **Storing passwords as plain text or MD5/SHA256** | Using fast cryptographic hashes | Cryptographic catastrophe. Fast hashes can be cracked via rainbow tables in seconds. We use Bcrypt via `passlib` with salt rounds. |

---

## 5. Why We Thought Of It
In professional football analytics, comparing players without accounting for position groups or playing time is useless (e.g., comparing a striker's pass completion with a goalkeeper's). By architecting our schema around `position_group` (`goalkeeper`, `defender`, `midfielder`, `forward`) and precomputing rate statistics per 90 minutes, our models can execute instant, fair comparisons across any league.

---

## 6. Questions The Judge Can Ask & Winning Answers

### Q1: "Why did you separate `Player` and `PlayerSeasonStats` into two different tables?"
> **Winning Answer**: 
> "Because a player's demographic identity (name, date of birth, nationality, height) is invariant over time, whereas their performance statistics vary by season, club, and competition. Normalising this into a 1-to-many relationship enables historical multi-season tracking, career trajectory analysis, and longitudinal machine learning without data duplication."

### Q2: "How does the schema prevent someone from distorting the ranking with a negative weight?"
> **Winning Answer**: 
> "At the boundary layer, the Pydantic schema `RankRequest` executes a `@field_validator('weights')`. Any negative float value is rejected with an HTTP 422 Unprocessable Entity and an explicit error message before the database is ever queried or CPU cycles are consumed."

### Q3: "Why store `date_of_birth` and compute `age` rather than just storing `age`?"
> **Winning Answer**: 
> "Storing only `age` as an integer creates stale data as calendar years pass. Storing `date_of_birth` as an immutable date allows dynamic calculation of age at any specific valuation date, preventing data leakage in historical backtesting."
