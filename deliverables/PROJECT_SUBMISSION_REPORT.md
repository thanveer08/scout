# 📘 Bananas — Comprehensive Project Submission Report

**Project Title**: Bananas: AI-Powered Football Scouting & Player Intelligence Platform  
**Repository**: `https://github.com/thanveer08/scout`  
**Version**: 2.0.0 (2025/2026 Real-Player Edition)  

---

## Abstract

Football player recruitment represents a multi-billion-euro market characterized by high financial risk, geographic scouting bottlenecks, and cognitive bias. **Bananas** is a full-stack decision-support intelligence platform engineered to empower football analysts, sporting directors, and scouts to identify, benchmark, and value players globally using verifiable performance data. Built on a **FastAPI** backend, **SQLAlchemy/SQLite** relational schema, **Scikit-Learn** machine learning valuation pipeline, **Cosine Similarity** benchmarking service, and **Google Gemini (`gemini-3.6-flash`)** natural-language interface, the system operates over **3,000 authentic 2025/2026 global footballers** with **100% internet profile picture coverage** (`2,344` Wikimedia Commons portraits + `656` UI avatars). Unlike opaque "black-box" AI predictors that hallucinate player statistics, Bananas strictly isolates language understanding from deterministic scoring mathematics, ensuring every candidate ranking (`0–100`) is fully auditable, unit-tested (`50/50 pytest assertions passing`), and deployment-ready via Docker and Render.com blueprints.

---

## 1. Introduction & Problem Statement

### 1.1 Background
Every transfer window, professional clubs invest billions of euros in player acquisitions. However, scouting departments face severe operational constraints:
1. **Attention Bottleneck**: Human scouts can physically or digitally evaluate only a small fraction of global matches, causing clubs to overlook high-performing prospects in secondary leagues or emerging squads.
2. **Volume & Context Bias**: Raw season totals (e.g., 12 goals) mislead recruiters when compared without per-90-minute normalization, team possession share, or age-curve adjustment.
3. **Opaque Analytics & LLM Hallucinations**: Traditional predictive tools hide scores behind non-explainable weights, while naive Large Language Model chatbots invent plausible-sounding statistics, market prices, and scouting histories.

### 1.2 Core Aim & Objectives
The primary aim of **Bananas** is to build an **interpretable, interactive, and resilient scouting decision-support system** rather than an automated replacement for human judgment. Specific objectives include:
- Ingest and normalize **3,000 authentic footballers** calibrated to **2025/2026** clubs, ages, valuations, and per-90 metrics.
- Resolve working internet profile photographs for every player in the database so scouts recognize candidates visually across all views.
- Provide a **deterministic, weighted multi-metric ranking engine** supporting both Min-Max (`0–100`) and Percentile-Rank normalization with automatic inversion for lower-is-better attributes (`age`, `value`, `yellow_cards`).
- Train and persist a supervised **Random Forest Regressor** to flag statistical market inefficiencies (undervalued candidates).
- Integrate **Google Gemini Generative AI** with strict Pydantic/allowlist validation and an automatic **Domain-Specific Football Parser** fallback so searches never stall or crash.
- Deliver an engaging interactive frontend featuring a cartoonish football kickoff goal-scoring intro, animated scouting mascots, radar charts, and user authentication.

---

## 2. System Architecture & Technology Stack

### 2.1 Layered Architecture Overview

```
+-------------------------------------------------------------------------+
|                    PRESENTATION TIER (frontend/)                        |
|  HTML5 • CSS3 Keyframe Animations • Vanilla JS • Chart.js Radar Charts  |
|  Cartoon Kickoff Goal Curtain • Mascot Search Parade • AI Key Modal     |
+------------------------------------+------------------------------------+
                                     | REST / JSON (CORS-enabled)
+------------------------------------v------------------------------------+
|                      API & SECURITY TIER (FastAPI)                      |
|  Routers: /players, /rank, /scouting, /auth, /profiles, /shortlist      |
|  Pydantic v2 Schemas • JWT (HS256) • Passlib/Bcrypt Password Hashing    |
+------------------------------------+------------------------------------+
                                     |
        +----------------------------+----------------------------+
        |                            |                            |
+-------v--------+         +---------v---------+        +---------v-------+
| LLMService     |         | ScoringEngine     |        | ML & Similarity |
| Gemini 3.6 API |         | Min-Max/Percentile|        | RandomForest200 |
| (httpx Async + |         | StatRegistry (25) |        | Cosine Vector   |
|  Rule Fallback)|         | Transparent Math  |        | Similarity      |
+----------------+         +---------+---------+        +---------+-------+
                                     |                            |
+------------------------------------v----------------------------v-------+
|                 PERSISTENCE & ETL TIER (SQLAlchemy / SQLite)            |
|  Tables: clubs, players, player_season_stats, player_valuations, users, |
|          scouting_profiles, shortlists                                  |
|  Artifacts: players_fifa23.csv, player_images.json, value_model.joblib  |
+-------------------------------------------------------------------------+
```

### 2.2 Complete Technology Matrix

| Layer | Technology | Specific Role in Bananas |
| :--- | :--- | :--- |
| **Backend Framework** | Python 3.11+, FastAPI, Uvicorn | High-speed ASGI REST API with automatic Swagger/OpenAPI docs (`/docs`). |
| **Validation** | Pydantic v2, `pydantic-settings` | Enforces strict input constraints on stat names, positive weights, and config. |
| **Database & ORM** | SQLite + SQLAlchemy 2.0 | Zero-config relational persistence across 7 normalized tables. |
| **Authentication** | `python-jose` (HS256 JWT) + `passlib`/`bcrypt` | Secures analyst shortlists and saved scoring profiles. |
| **Machine Learning** | `scikit-learn` (`RandomForestRegressor`), `joblib`, `numpy`, `pandas` | Trains, evaluates, serializes, and infers player market valuations & cosine similarity. |
| **Generative AI** | Google Gemini REST API (`gemini-3.6-flash`) via async `httpx` | Parses English queries into JSON filters/weights and drafts Markdown dossiers. |
| **Frontend UI** | HTML5, CSS3 Animations, ES6+ JavaScript, Chart.js | Interactive SPA mounted at `/dashboard/` with radar charts and SVG animations. |
| **Testing** | `pytest`, `fastapi.testclient` | 50 automated unit + end-to-end integration tests. |
| **Deployment** | Docker, `docker-compose.yml`, `render.yaml` | Containerized single-service deployment ready for Render.com & GitHub CI. |

---

## 3. Data Engineering & 2026 Player Visual Pipeline

### 3.1 Real-Player Dataset & 2026 Calibration (`ingest_real_players.py`)
- **Population**: **3,000 authentic footballers** extracted from world football rosters (`players_fifa23.csv`) merged with a curated 2024–2026 breakout superstar and transfer calibration dataset.
- **2026 Roster & Valuation Updates**: Reflects current club moves (e.g., Kylian Mbappé → Real Madrid CF), age progression (`+3 years`), age-curve valuation scaling, and emerging 2026 elites including **Lamine Yamal** (FC Barcelona, €180M), **Pau Cubarsí**, **Cole Palmer**, **Kobbie Mainoo**, **João Neves**, and **Endrick**, alongside top assets like **Erling Haaland** (€200M), **Vinícius Jr.** (€200M), and **Jude Bellingham** (€180M).
- **ETL Data Cleaning (`etl.py`)**: Deduplicates `player_id`, clamps ages to `[15, 45]`, rejects invalid position groups, clamps negative minutes/market values to zero, and computes standardized per-90 rates (`goals_per_90`, `xg_per_90`, `key_passes_per_90`, `progressive_passes_per_90`, etc.).

### 3.2 Real Internet Player Portrait Pipeline (`fetch_player_images.py`)
- **Problem Diagnosed**: Legacy SoFIFA URLs (`cdn.sofifa.net`) returned `HTTP 403 Forbidden` due to CDN hotlink restrictions, preventing images from loading in web browsers.
- **Engineering Fix**: Implemented a multi-pass concurrent Wikipedia MediaWiki `prop=pageimages` resolver (`50 titles/batch`, 8–10 worker threads) with `"(footballer)"` suffix matching and footballer search fallbacks:
  - **2,344 players** matched directly to verified, publicly accessible **Wikimedia Commons** portraits (`thumb.wikimedia.org`, verified `HTTP 200`).
  - **656 remaining players** assigned deterministic internet avatar URLs via `ui-avatars.com` styled in Bananas Midnight/Gold (`#0f172a` / `#facc15`).
- **Persistence**: Saved all 3,000 mappings to [`backend/app/data/player_images.json`](../backend/app/data/player_images.json), updated both `scout.db` and `ai_scout.db`, and wired `ingest_real_players.py` so fresh cloud deployments load verified images automatically. An inline SVG `onerror` shield on the frontend guarantees zero broken icons even under offline conditions.

---

## 4. Algorithmic & AI Models

### 4.1 Deterministic Scoring Engine (`scoring_engine.py` & `stat_registry.py`)
The scoring engine is completely pure (stateless, zero DB or AI calls inside math routines) and operates exclusively over **25 allowlisted metrics** in `StatRegistry`.

For a filtered comparison cohort of $N$ eligible players and user weights $w_1, \dots, w_k$ (normalized so $\sum w_i = 1.0$):
1. **Normalization (0–100)**:
   - **Min-Max**: $\text{norm}(x) = \frac{x - \min}{\max - \min} \times 100$ (identical values yield $50.0$; `None` yields $0.0$).
   - **Percentile Rank**: $\text{norm}(x) = \frac{\text{rank}(x)}{N - 1} \times 100$ (robust to statistical outliers).
2. **Direction Inversion**: For metrics marked `direction="lower"` (`age`, `value`, `discipline`/yellow cards), scores are inverted: $\text{adj}(x) = 100.0 - \text{norm}(x)$.
3. **Weighted Composite Score**:
   $$\text{Total Score} = \sum_{i=1}^{k} w_i \cdot \text{adj}_i(x)$$
4. **Explainability & Coverage**: Returns exact `StatContribution` records (`raw_value`, `normalised_value`, `weight`, `weighted_score`) and `data_coverage` (fraction of non-null stats) per candidate.

### 4.2 Supervised ML Market Value Model (`ml_service.py`)
To flag potentially undervalued signings without manual bias:
- **Features (18 Total)**: 16 continuous attributes (`age`, `minutes_played`, `goals`, `assists`, `goals_per_90`, `assists_per_90`, `xg_per_90`, `xa_per_90`, `passes_completed_pct`, `key_passes_per_90`, `progressive_passes_per_90`, `progressive_carries_per_90`, `tackles_per_90`, `interceptions_per_90`, `aerial_duels_won_pct`, `dribbles_completed`) + 2 label-encoded categorical features (`position_group`, `league`).
- **Architecture & Target Transformation**: `StandardScaler` + `RandomForestRegressor(n_estimators=200, max_depth=15, min_samples_split=5, min_samples_leaf=2, random_state=42)` predicting $\log(1 + \text{market\_value\_eur})$ to compress extreme right-skew across €2M–€200M valuations.
- **Verified Evaluation Results (`backend/ml_models/metrics.json`)**:
  - **Training Set**: 2,400 players | **Held-Out Test Set**: 600 players
  - **$R^2$ Goodness of Fit**: **`0.6648`**
  - **Mean Absolute Error (MAE)**: **`€4,287,060.30`**
  - **Root Mean Squared Error (RMSE)**: **`€11,119,938.08`**
  - **Top Feature Importances**: `age` (`32.04%`), `progressive_passes_per_90` (`13.50%`), `tackles_per_90` (`9.42%`), `passes_completed_pct` (`9.39%`), `dribbles_completed` (`8.61%`), `progressive_carries_per_90` (`6.61%`).
- **Value Gap Signal**: Players where `predicted_value_eur > actual_value_eur` are ranked by positive `value_gap_eur` and `gap_percentage` with an explicit screening-signal disclaimer.

### 4.3 Statistical Similarity Engine (`similarity_service.py`)
Finds stylistic replacements using unit-length **Cosine Similarity** over position-specific feature subsets (`SIMILARITY_FEATURES_BY_POSITION`):
$$\text{Similarity}(A, B) = \frac{A \cdot B}{\|A\| \|B\|} \in [-1, 1]$$
Cosine similarity compares tactical *profile ratios* rather than raw Euclidean magnitude, making it resilient when comparing players across high-possession and counter-attacking clubs.

### 4.4 Google Gemini Generative AI & Guardrails (`llm_service.py`)
- **Non-Blocking Async REST Integration**: Uses `httpx.AsyncClient` targeting Google Generative Language REST API (`gemini-3.6-flash`, cascading to `gemini-3.8-flash` / `gemini-3.7-flash` / `gemini-2.5-flash`) with strict timeouts (`4.0s` parse / `7.0s` report) and JSON schema enforcement (`responseMimeType: "application/json"`).
- **Zero-Hallucination Separation**: Gemini parses English into validated JSON parameters or summarizes returned SQL records in Markdown—it **never** ranks players directly or fabricates metrics.
- **Resilient Domain Fallback**: If an API key is absent or upstream Gemini experiences congestion (`HTTP 429/503` or timeout), Bananas automatically engages an enhanced regex/keyword parser (supporting position aliases like striker, winger, CB, DM, budget thresholds like `under €20M`, and age rules like `under 25`) and template reporter so searches complete reliably every time.

---

## 5. Interactive Frontend & User Experience (`frontend/`)

1. **Bananas Brand Identity**: Rebranded across UI, API root, schemas, and docs in Dark Stadium Midnight (`#090d16`), Electric Banana Gold (`#facc15`), and Pitch Emerald (`#10b981`).
2. **Cartoon Football Kickoff Intro**: Opening the app triggers an animated SVG football pitch where cartoon teammate `#7` passes to **Captain Banana `#10`**, who kicks a spinning soccer ball past a diving cartoon goalkeeper into a rippling goal net (`GOOOAAAL!! 🍌`) before revealing the platform (with instant `Skip Kickoff` & `🎬 Kickoff` replay buttons).
3. **Animated Scouting Mascots**: Executing AI/ML searches activates a bouncing parade of football mascots (**Captain Banana #10**, **Scout Fox**, **Radar Keeper**) juggling a ball with dynamic telemetry commentary.
4. **Universal Player Portraits**: Circular profile photos (`image_url`) render directly in front of player names across all 7 UI surfaces (NL Scout, Formula Builder, Undervalued ML, Player Database, Shortlists, Similar Players, and Player Detail Modal).
5. **Visual Analytics**: Chart.js 6-axis tactical Radar Charts + formatted Markdown AI Intelligence Reports.

---

## 6. Verification & Automated Testing Results

All unit and end-to-end API tests were executed after the final backend modifications via `pytest backend/tests -q`:
- **Total Tests**: **50 Passed, 0 Failed** (`100% Pass Rate`).
- **Verified Live Endpoints**:
  - `GET /` → `{"name": "Bananas"}` (`HTTP 200`)
  - `GET /health` → `{"status": "healthy", "players_in_db": 3000}` (`HTTP 200`)
  - `GET /scouting/ai-status` → `{"connected": true, "model": "gemini-3.6-flash", "mode": "Live Generative AI"}` (`HTTP 200`)
  - `POST /scouting/search` → Evaluated 60 eligible U25 strikers and returned ranked candidates led by **Erling Haaland (`100.0`)** and **Dušan Vlahović (`90.27`)** with verified Wikimedia portrait URLs (`HTTP 200`).

---

## 7. Deployment Architecture (GitHub + Render.com)

The repository (`https://github.com/thanveer08/scout`) is container-ready and configured for Render.com cloud hosting via:
- [`Dockerfile`](../Dockerfile): Python 3.11 slim image bundling `backend/` + `frontend/` static assets and running `uvicorn app.main:app --host 0.0.0.0 --port 8000` with built-in `/health` probe.
- [`render.yaml`](../render.yaml): Infrastructure-as-Code Render Blueprint defining the `bananas-football-scout` Docker web service, automatic `SECRET_KEY` generation, and `GEMINI_API_KEY` environment binding.

---

## 8. Limitations & Future Scope

### Current Limitations
- **On-Pitch Intangibles**: Statistical metrics do not capture leadership, dressing-room culture, injury medicals, or off-ball tactical discipline.
- **League Strength Equivalence**: Cross-league comparisons (e.g., Eredivisie vs. Premier League) currently rely on user filtering rather than automatic Elo difficulty weighting.
- **Single-Season Snapshot**: ML value estimation uses single-season performance calibrated to 2026 rather than multi-year longitudinal progression curves.

### Future Enhancements
1. **League Difficulty Coefficients**: Weight per-90 output by UEFA/Opta club Elo strength indices.
2. **Multi-Season Progression Vectors**: Ingest 3-year time-series trajectories for breakout forecasting.
3. **Vercel Next.js Companion App**: Pair the interactive Next.js + Framer Motion frontend generated via `deliverables/VERCEL_V0_PROMPT.md` with the Render FastAPI backend.

---

## 9. Conclusion

**Bananas** successfully bridges modern sports data science, supervised machine learning, guarded generative AI, and playful interactive design into a cohesive full-stack platform. By strictly separating natural-language query interpretation from deterministic, unit-tested scoring mathematics—and pairing 3,000 real 2026 player profiles with verified internet photography—Bananas provides an accurate, transparent, and memorable foundation for modern football recruitment intelligence.
