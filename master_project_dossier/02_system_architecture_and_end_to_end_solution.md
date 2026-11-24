# Master Project Dossier: Section 2
# System Architecture & End-to-End Solution

---

## 1. System Architecture Diagram

The system employs a clean, decoupled, layered micro-architecture. All statistical computations and ML inferences execute entirely in-process within sub-5-millisecond latency bounds, with no external network latency dependencies.

```mermaid
flowchart TD
    subgraph CLIENT_TIER["Client Layer (Browser)"]
        UI["Sports Analytics Web Application\n(Vanilla ES6+, CSS3, Chart.js 4.4)"]
        TAB1["1. Prompt Scout\n(Natural Language)"]
        TAB2["2. Formula Builder\n(Custom Weights)"]
        TAB3["3. Undervalued Detector\n(ML Value Gap)"]
        TAB4["4. Player Explorer\n(Search & Radars)"]
        TAB5["5. Tactical Twins\n(Cosine Similarity)"]
        UI --- TAB1 & TAB2 & TAB3 & TAB4 & TAB5
    end

    subgraph API_GATEWAY["API & Orchestration Layer (FastAPI ASGI)"]
        ROUTER["FastAPI Router Gateway\n(/rank, /players, /scouting, /auth, /profiles)"]
        CORS["CORS Middleware\n(Allow Regex: .*)"]
        AUTH_MID["JWT Authentication & Native Bcrypt Security"]
        ALLOWLIST["Stat Registry Allowlist Guard\n(24+ Whitelisted Metric Columns)"]
        ROUTER --- CORS & AUTH_MID & ALLOWLIST
    end

    subgraph SERVICE_TIER["Core Analytical & Intelligence Services"]
        SE["Deterministic Scoring Engine\n(Min-Max & Percentile Normalisation)"]
        ML["Random Forest Valuation Model\n(200 Trees, Log1p Target, Anomaly Gap)"]
        SIM["Position-Aware Similarity Engine\n(Cosine Vector Metric)"]
        LLM["Generative AI Scout Service\n(Gemini 2.0 / 1.5 Flash + Fallback)"]
    end

    subgraph DATA_TIER["Data & Storage Layer (SQLite / PostgreSQL)"]
        DB[(ai_scout.db\nSQLAlchemy ORM)]
        T_PLAYERS["players\n(3,000 Real 2026 Athletes)"]
        T_CLUBS["clubs\n(388 Verified Clubs)"]
        T_STATS["player_season_stats\n(2025-2026 Per-90 Rates)"]
        T_VAL["player_valuations\n(2026 EUR Valuations)"]
        T_USERS["users & shortlists\n(Recruiter Profiles)"]
        DB --- T_PLAYERS & T_CLUBS & T_STATS & T_VAL & T_USERS
    end

    CLIENT_TIER <==>|"REST HTTP / JSON\n(Sub-10ms Latency)"| API_GATEWAY
    API_GATEWAY <==> SERVICE_TIER
    SERVICE_TIER <==>|"Thread-Isolated ORM Sessions"| DATA_TIER
```

---

## 2. End-to-End Operational Workflows

### 2.1 Workflow 1: Conversational Natural Language Search ("Prompt Scout")
1. **User Prompt Submission**: The user enters a plain-English recruitment brief (e.g. *"Find me a young creative playmaker under 23 with high key passes and passing under €40M"*).
2. **Generative AI Parsing**: The LLM Service parses the unstructured string against a strict system schema and extracts:
   - Filters: `{"position_group": "midfielder", "max_age": 23, "max_market_value": 40000000, "min_minutes": 450}`
   - Weights: `{"passing": 0.35, "key_passes": 0.45, "age": 0.20}`
3. **Allowlist Security Validation**: The Pydantic request validator passes extracted stat keys through the `StatRegistry` allowlist. Unregistered or malicious keys are rejected before any query is formed.
4. **Relational Pre-Filtering**: SQLAlchemy queries `player_season_stats` joined with `players` and `player_valuations`, selecting only candidates meeting hard criteria.
5. **Deterministic Normalisation & Scoring**: The eligible cohort is normalized across the specified metrics and ranked deterministically.
6. **Grounded Narrative Compilation**: Top 5 candidate breakdowns are passed to Gemini with a zero-hallucination prompt. The LLM produces an executive scout report referencing *only* the returned numbers.

### 2.2 Workflow 2: Custom Formula Builder (Multi-Criteria Decision Analysis)
1. **Recruiter Weight Allocation**: The recruiter chooses a position group (e.g. `defender`) and adjusts interactive weight sliders (e.g. Tackles: 30%, Interceptions: 25%, Aerial Won %: 25%, Progressive Passes: 20%).
2. **Normalisation Selection**: The user selects **Min-Max** (default linear distribution) or **Percentile Ranking** (rank-frequency distribution).
3. **Directional Inversion**: For inverse metrics (e.g. `age`, `yellow_cards`, `market_value_eur`), the engine automatically flips polarity:
   $$\hat{x} = 100 - \hat{x}_{raw}$$
4. **Sub-millisecond Ranking**: The client receives a ranked leaderboard with an itemized score breakdown for every candidate.

### 2.3 Workflow 3: Machine Learning Market Inefficiency Detector
1. **Feature Extraction**: 16 rate statistics + encoded categorical features (`position_group`, `league`) are extracted for all active players.
2. **Supervised Regression Inference**: The pre-trained Random Forest model computes the predicted intrinsic market valuation ($\hat{V}_{EUR}$) for each player:
   $$\hat{V}_{EUR} = \exp\left(\text{RF}(X)\right) - 1$$
3. **Valuation Spread Calculation**:
   $$\text{Value Gap} = \hat{V}_{EUR} - V_{actual}$$
   $$\text{Gap Percentage} = \frac{\hat{V}_{EUR} - V_{actual}}{V_{actual}} \times 100\%$$
4. **Opportunity Flagging**: Players with positive value gaps exceeding €5M and 25%+ are highlighted as potential market arbitrage targets.

### 2.4 Workflow 4: Tactical Vector Twin Finder
1. **Target Selection**: The recruiter selects a benchmark player (e.g. Pedri, Rodri, or Mbappé).
2. **Vector Construction**: The engine builds an $N$-dimensional tactical profile vector from their per-90 rates:
   $$\vec{u} = \left[g_{p90}, a_{p90}, pass\%, key_{p90}, prog_{p90}, tackles_{p90}, inter_{p90}, dribbles, aerial\%\right]$$
3. **Cosine Similarity Computation**: Measures the cosine of the angle between the target vector $\vec{u}$ and every candidate vector $\vec{v}$ within the same positional cohort:
   $$\text{Similarity}(\vec{u}, \vec{v}) = \frac{\vec{u} \cdot \vec{v}}{\|\vec{u}\|_2 \|\vec{v}\|_2}$$
4. **Candidate Surfacing**: Returns the top statistical twins ranked by angular similarity ($0.0 - 1.0$), allowing clubs to discover affordable replacements in secondary leagues.

---

## 3. Relational Database Schema Design

```mermaid
erDiagram
    CLUBS ||--o{ PLAYERS : "employs"
    PLAYERS ||--o{ PLAYER_SEASON_STATS : "records"
    PLAYERS ||--o{ PLAYER_VALUATIONS : "valued_at"
    USERS ||--o{ SCOUTING_PROFILES : "owns"
    USERS ||--o{ SHORTLISTS : "bookmarks"
    PLAYERS ||--o{ SHORTLISTS : "shortlisted_in"

    CLUBS {
        int club_id PK
        string name
        string league
        string country
    }

    PLAYERS {
        int player_id PK "Unique FIFA ID"
        string name
        date date_of_birth
        int age
        string nationality
        string position
        string position_group
        int height_cm
        string foot
        int current_club_id FK
        string current_club_name
        string image_url
    }

    PLAYER_SEASON_STATS {
        int id PK
        int player_id FK
        string season
        string competition
        int minutes_played
        int appearances
        int goals
        int assists
        float goals_per_90
        float assists_per_90
        float xg
        float xa
        float passes_completed_pct
        float key_passes_per_90
        float progressive_passes_per_90
        float tackles_per_90
        float interceptions_per_90
        float aerial_duels_won_pct
        int dribbles_completed
    }

    PLAYER_VALUATIONS {
        int id PK
        int player_id FK
        date date
        float market_value_eur
    }

    USERS {
        int user_id PK
        string email UK
        string username UK
        string hashed_password
        string role
        boolean is_active
    }
```
