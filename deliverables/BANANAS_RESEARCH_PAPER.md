# BANANAS: An Explainable Multi-Criteria, Supervised Machine Learning, and Guarded Generative-AI Decision-Support Platform for Global Football Player Scouting

**Project Repository:** `https://github.com/thanveer08/scout`  
**Live Cloud Frontend (Vercel):** `https://bananas-scout.vercel.app`  
**Live Cloud API Engine (Render):** `https://bananas-football-scout.onrender.com`  
**Platform Version:** `2.0.0` (2025/2026 Calibrated Real-Player Corpus)  
**Document Type:** Comprehensive Technical & Academic Research Report  

---

## Abstract

Professional football recruitment is a multi-billion-euro capital allocation problem characterized by acute human attention bottlenecks, cross-league scale disparities, opaque proprietary analytics, and—more recently—numerical hallucination risks introduced by naïvely prompted Large Language Models (LLMs). This paper presents **BANANAS** (*Benchmarking Athletes via Normalised Analytics, Natural-language AI & Similarity*), a full-stack sports decision-support system engineered to make global talent identification transparent, mathematically auditable, and accessible through conversational language. Rather than delegating candidate evaluation to opaque end-to-end neural rankers or unconstrained chatbots, BANANAS introduces a **strictly decoupled hybrid architecture**: Google Gemini (`gemini-3.6-flash` with multi-model fallback and deterministic regex recovery) acts strictly as a bounded semantic parser and grounded Markdown summarizer, while all quantitative ranking is executed by a stateless **Multi-Attribute Utility Theory (MAUT) Scoring Engine** constrained by a **25-metric `StatRegistry` allowlist**. Market inefficiencies are surfaced via an 18-feature **`RandomForestRegressor`** trained with $\log(1 + V)$ target compression over **3,000 authentic 2025/2026 calibrated professional footballers** across **388 clubs**, while tactical replacements are discovered through **position-subspace Cosine Similarity**. Additionally, to resolve broken legacy CDN imagery, a concurrent MediaWiki portrait pipeline achieves **100% visual coverage** (**2,344 Wikimedia Commons portraits** and **656 styled fallback avatars**). Evaluated on a held-out 600-player split, the valuation model achieves $R^2 = 0.6648$ ($\text{MAE} = €4,287,060.30$), and the complete REST platform passes **50/50 automated unit and integration tests** (`pytest`) across both a zero-dependency embedded dashboard (`/dashboard/`) and a production **Next.js 16** proxy frontend deployed on **Vercel**.

**Index Terms:** *Football Analytics, Decision Support Systems, Multi-Criteria Decision Analysis, Random Forest Regression, Cosine Similarity, Guarded Large Language Models, Sports Recruitment, Full-Stack Cloud Architecture.*

---

## I. Introduction

### A. Background and Financial Stakes

Player acquisition in elite association football routinely involves multi-million-euro transfer commitments, multi-year wage liabilities, and high sportif opportunity costs. Despite growing adoption of event-stream and optical tracking data, day-to-day recruitment workflows across most clubs remain fragmented between subjective live scouting notes, static spreadsheet exports, and black-box commercial vendor scores.

### B. Problem Statement

Empirical analysis of conventional football scouting workflows reveals five compounding structural failures that BANANAS is designed to solve:

1. **Human Attention Bottleneck:** Even well-funded recruitment departments can thoroughly watch only a small fraction of live matches globally each season (often cited around ~200 live fixtures per scout annually), leaving undervalued performers in secondary European leagues (e.g., Liga Portugal, Eredivisie) or mid-table squads under-scouted relative to Big-5 league headliners.
2. **Volume and Context Distortion ("Highlight-Reel Illusion"):** Comparing raw counting statistics (e.g., total goals or total tackles) across unequal playing minutes or contrasting possession styles systematically penalizes rotation players, young prospects, and low-block defenders. Fair comparison requires per-90-minute rate normalization and distribution-aware scaling.
3. **Black-Box Algorithmic Trust Deficit:** When an algorithm outputs an unexplained opaque score (e.g., *"Rating: 87"*), sporting directors and technical boards cannot audit *why* Candidate A outranked Candidate B or defend capital expenditure against board scrutiny.
4. **Generative AI Numerical Hallucination:** Directly feeding raw sports tables into general-purpose LLMs leads to fabricated statistics, confused club histories, inconsistent arithmetic across rows, prohibitive prompt token overhead, and non-deterministic rankings across runs.
5. **Broken Visual Assets & High-Friction Setup:** Legacy open datasets rely on hotlink-blocked game CDN URLs (`HTTP 403 Forbidden`), stripping candidate tables of visual identity, while complex analytics prototypes often fail evaluation when evaluators lack heavy Node/database tooling.

### C. Nomenclature and Identity (*"Why Bananas?"*)

In domain terminology, **BANANAS** is both a technical acronym—**B**enchmarking **A**thletes via **N**ormalised **A**nalytics, **N**atural-language **A**I & **S**imilarity—and a cultural nod to *football's most iconic physics anomaly* ("banana kicks" / swerving curlers pioneered by players like Roberto Carlos) combined with approachable, memorable UX design aimed at stripping dry spreadsheet fatigue out of data scouting.

### D. Summary of Core Contributions

This work delivers six integrated engineering and analytical contributions:
1. **Explainable Deterministic Ranking Core:** A pure-Python MAUT engine (`ScoringEngine`) supporting both Min-Max and Percentile-Rank normalization with automatic direction inversion and per-stat contribution breakdowns over 25 allowlisted metrics.
2. **Log-Transformed Valuation Anomaly Detector:** A persisted 200-tree `RandomForestRegressor` predicting fair-market value in EUR and surfacing statistical "value gaps" with full feature-importance attribution.
3. **Position-Subspace Cosine Twin Finder:** Angular vector similarity computed strictly over role-relevant feature subspaces (`goalkeeper`, `defender`, `midfielder`, `forward`).
4. **Guarded Async Gemini Integration:** Non-blocking `httpx.AsyncClient` REST orchestration targeting `gemini-3.6-flash` with JSON schema enforcement, strict timeout bounds, multi-model fallback, and deterministic domain-specific parser recovery.
5. **3,000-Player 2026 Calibrated Corpus & 100% Portrait Pipeline:** Authenticated multi-table SQLite/SQLAlchemy database updated to 2025/2026 clubs/valuations and paired with a concurrent MediaWiki resolver yielding 3,000 non-broken internet image URLs.
6. **Production Dual-Frontend Cloud Deployment:** An embedded zero-build HTML5/Chart.js SPA (`/dashboard/`) plus a decoupled **Next.js 16 (Turbopack)** web interface deployed on **Vercel** (`bananas-scout.vercel.app`) communicating via an edge proxy route to **FastAPI** on **Render** (`bananas-football-scout.onrender.com`).

---

## II. Related Work & Architectural Trade-Offs

Software architecture in high-stakes sports intelligence is defined as much by rejected paradigms as selected mechanisms. Table I synthesizes eight formal **Architectural Decision Records (ADRs)** documented during the engineering of BANANAS (`master_project_dossier/05_why_and_why_not_architectural_decisions.md`).

| ADR | Chosen Architecture | Rejected Alternative | Technical & Empirical Justification |
| :--- | :--- | :--- | :--- |
| **ADR-1** | Deterministic MAUT Utility Engine ($Score = \sum w_i \hat{x}_i$) | End-to-End Deep Neural Ranker (MLP / Transformer) | Zero black-box drift; exact per-feature auditability (`StatContribution`); instant tactical weight tuning without model retraining. |
| **ADR-2** | `RandomForestRegressor` (200 trees, $\log(1+V)$) | Deep Tabular Networks (MLP / TabNet) | Tree ensembles outperform deep nets on tabular corpora under 100k rows; immune to feature multicollinearity; native MDI feature importance; sub-4s training and zero heavy PyTorch/TF binary bloat. |
| **ADR-3** | Position-Aware Cosine Similarity ($\cos \theta$) | Euclidean ($L_2$) / Manhattan ($L_1$) Distance | Captures tactical *style ratios* (vector direction) rather than raw volume/minutes (vector magnitude); bounded output and reduced outlier distortion. |
| **ADR-4** | Dual Normalisation (Min-Max + Percentile) | Single Fixed Scaling Method | Min-Max preserves linear spacing within leagues; Percentile neutralizes generational outliers (e.g., 1.0+ goals/90 anomalies) in cross-league cohorts. |
| **ADR-5** | Curated 3,000-Player Local Corpus (`scout.db`) | Live On-the-Fly Web Scraping (FBref / Transfermarkt) | Eliminates Cloudflare blocks, HTTP 429 bans, and 2.5–6.0s scrape latencies; guarantees <4ms SQL query latency and deterministic reproducibility. |
| **ADR-6** | `StatRegistry` Column Allowlist + Pydantic v2 | Dynamic String-Interpolated SQL (`f"SELECT {col}"`) | Completely prevents SQL injection via column identifiers and blocks cross-position metric misuse (e.g., outfield shooting vs. keeper stats). |
| **ADR-7** | Dual UI: Embedded Vanilla SPA + Vercel Next.js 16 | Monolithic Heavy SPA Only | Classic `/dashboard/` enables zero-Node local evaluation in <75KB; Vercel Next.js 16 companion enables global edge CDN distribution and modern UI/UX. |
| **ADR-8** | Decoupled Hybrid GenAI (NL Parse + Grounded Report) | Pure End-to-End LLM Table Prompting | Avoids sending 3,000 rows (~1.5M tokens/query) into LLM context windows; eliminates arithmetic hallucinations while keeping query latency bounded. |

---

## III. System Architecture & Full-Stack Implementation

### A. End-to-End Cloud & Intelligence Architecture

BANANAS separates concerns across four distinct operational tiers: **Presentation**, **API & Edge Proxy**, **Core Intelligence**, and **Relational & Artifact Persistence**. Figure 1 illustrates the deployed request lifecycle across Vercel, Render, and Google Gemini.

```mermaid
flowchart TB
    subgraph ClientTier["Presentation Tier (Dual Frontend)"]
        V["Vercel Cloud SPA: bananas-scout.vercel.app\nNext.js 16.4.6 · React 19 · Tailwind CSS v4\nCartoon Kickoff Curtain · Mascot Stage · Shortlists"]
        C["Embedded SPA: /dashboard/\nVanilla ES6+ · HTML5 · Chart.js Radar\nZero-Build Fallback UI (<75 KB)"]
    end

    subgraph ProxyTier["Edge Proxy & Security Boundary"]
        P["Next.js Route Handler: /api/bananas/[...path]\n45s Cold-Start Timeout · Bearer Header Forwarding"]
        F["FastAPI ASGI Server (Render Docker / Uvicorn)\nPydantic v2 Validation · CORS · HS256 JWT + bcrypt"]
    end

    subgraph IntelligenceTier["Intelligence & Computational Services"]
        LLM["LLMService (llm_service.py)\nAsync httpx -> gemini-3.6-flash Cascade\n4s Parse / 7s Report + Domain Fallback"]
        SCORE["ScoringEngine (scoring_engine.py)\nStatRegistry (25 Allowlisted Metrics)\nMin-Max / Percentile · Direction Flip"]
        ML["MLService (ml_service.py)\nStandardScaler + RandomForestRegressor (200)\nlog1p Valuation Gap Signal"]
        SIM["SimilarityService (similarity_service.py)\nPosition-Subspace Unit Cosine Similarity"]
    end

    subgraph DataTier["Persistence & Precomputed Artifacts"]
        DB[("SQLite + SQLAlchemy 2.0 (scout.db)\n7 Tables · 3,000 Players · 388 Clubs")]
        ART["Artifacts: players_fifa23.csv · player_images.json\nvalue_model.joblib · metrics.json"]
    end

    V -->|"Same-Origin JSON"| P
    P -->|"HTTPS Upstream Proxy"| F
    C -->|"Direct Local / Render REST"| F
    F --> LLM
    F --> SCORE
    F --> ML
    F --> SIM
    SCORE --> DB
    ML --> ART
    SIM --> DB
    LLM -.->|"Grounded Top-N Context Only"| SCORE
```

### B. Complete Technology Matrix

| Layer | Technologies & Verified Versions | Specific Engineering Role |
| :--- | :--- | :--- |
| **Backend API** | Python 3.11+ (tested on 3.14 locally / 3.11 Docker), `fastapi==0.104.1`, `uvicorn[standard]==0.24.0` | High-concurrency ASGI REST service, OpenAPI Swagger documentation (`/docs`), static mount (`/dashboard/`). |
| **Validation & Config** | `pydantic==2.5.2`, `pydantic-settings==2.1.0`, `python-dotenv==1.0.0` | Strict schema enforcement, positive finite weight constraints, `top <= 200` DoS bounds, `.env` environment injection. |
| **Database & ORM** | SQLite + `sqlalchemy==2.0.23`, `alembic==1.13.0`, `aiosqlite==0.19.0` | Relational persistence across 7 normalized tables with composite indexing on `position_group`, `age`, `nationality`, `minutes_played`, and `market_value_eur`. |
| **Security & Auth** | `python-jose[cryptography]==3.3.0`, `bcrypt==4.1.2`, `passlib[bcrypt]==1.7.4` | Stateless `HS256` JWT bearer tokens and salted `bcrypt` password hashing (72-byte safe UTF-8 truncation). |
| **Machine Learning** | `scikit-learn==1.3.2`, `joblib==1.3.2`, `numpy==1.26.2`, `pandas==2.1.4` | Random Forest market valuation pipeline (`value_model.joblib`), StandardScaler normalization, and vectorized matrix cosine similarity. |
| **Generative AI** | Google Gemini REST API (`gemini-3.6-flash` default) + `httpx==0.25.2` | Asynchronous REST calls bypassing blocking SDK transport; structured JSON extraction (`responseMimeType: "application/json"`). |
| **Cloud Frontend** | `next==16.4.6`, `react@^19`, `tailwindcss@^4.3.3`, `lucide-react@^1.16.0`, `@vercel/analytics==1.6.1`, TypeScript `5.7.3` | Modern interactive SaaS interface (`vercel-frontend/`) deployed on Vercel with server-side proxy `/api/bananas/[...path]`. |
| **Embedded Frontend** | HTML5, CSS3 Keyframes, Vanilla ES6+, Chart.js (`frontend/`) | Self-contained 6-axis Radar visualization & kickoff animation served directly by FastAPI with zero Node.js dependency. |
| **Testing & DevOps** | `pytest==7.4.3`, `pytest-asyncio==0.23.2`, Docker, `render.yaml` | 50 automated unit & API integration tests; single-container Render blueprint and Vercel continuous hosting. |

### C. Relational Database Schema

The persistence layer (`backend/app/models/player.py`, `profile.py`, `user.py`) defines **seven normalized relational tables** in SQLite (`scout.db`):

1. **`clubs`** (`388` rows): `club_id` (PK), `name`, `league`, `country`.
2. **`players`** (`3,000` rows): `player_id` (PK), `name` (indexed), `date_of_birth`, `age` (indexed), `nationality` (indexed), `position`, `position_group` (indexed), `height_cm`, `foot`, `current_club_id` (FK -> `clubs.club_id`), `current_club_name`, `image_url`.
3. **`player_season_stats`** (`3,000` rows): `id` (PK), `player_id` (FK, indexed), `season` (`"2025-2026"`, indexed), `competition` (indexed), `minutes_played` (indexed), `appearances`, `goals`, `assists`, `goals_per_90`, `assists_per_90`, `xg`, `xa`, `xg_per_90`, `xa_per_90`, `passes_completed`, `passes_attempted`, `passes_completed_pct`, `key_passes`, `key_passes_per_90`, `progressive_passes`, `progressive_passes_per_90`, `through_balls`, `long_balls_completed_pct`, `crosses`, `crosses_per_90`, `progressive_carries`, `progressive_carries_per_90`, `dribbles_completed`, `dribbles_completed_pct`, `tackles`, `tackles_per_90`, `interceptions`, `interceptions_per_90`, `blocks`, `clearances`, `aerial_duels_won`, `aerial_duels_won_pct`, `shots`, `shots_on_target`, `shots_on_target_pct`, `yellow_cards`, `red_cards`, `fouls_committed`, `fouls_drawn`, with composite uniqueness on `(player_id, season, competition)`.
4. **`player_valuations`** (`3,000` rows): `id` (PK), `player_id` (FK, indexed), `date` (indexed), `market_value_eur` (indexed).
5. **`users`**: `user_id` (PK), `email` (unique, indexed), `username` (unique, indexed), `password_hash`, `created_at`.
6. **`scouting_profiles`**: `profile_id` (PK), `user_id` (FK, indexed), `name`, `description`, `weights_json`, `filters_json`, `normalisation_method` (`"min_max"` / `"percentile"`), `top_n`, `created_at`, `updated_at`.
7. **`shortlists`**: `id` (PK), `user_id` (FK, indexed), `player_id` (FK, indexed), `note`, `created_at`, enforced unique per `(user_id, player_id)`.

### D. Verified REST API Endpoints

Table II enumerates all HTTP routes exposed by the FastAPI application (`backend/app/main.py` & `backend/app/routers/*.py`).

| Domain | Method & Route | Auth | Purpose |
| :--- | :--- | :--- | :--- |
| **System** | `GET /`, `GET /health`, `GET /dashboard/` | Public | Service metadata (HTML browsers redirect to `/dashboard/`), DB health & count, embedded UI mount. |
| **Auth** | `POST /auth/register`, `POST /auth/login`, `GET /auth/me` | Public / Bearer | Bcrypt user creation, HS256 JWT token issuance, current user profile lookup. |
| **Players** | `GET /players`, `GET /players/{player_id}` | Public | Filtered/paginated roster search (`position_group`, `age`, `market_value`, `min_minutes`, `league`, `name`) and deep stat inspection. |
| **Ranking** | `POST /rank` | Public | Deterministic weighted ranking with Min-Max or Percentile normalization and per-stat breakdown. |
| **Scouting AI & ML** | `GET /scouting/ai-status`, `POST /scouting/ai-config` | Public | Live Gemini connectivity probe and runtime API-key/model configuration. |
| **Scouting AI & ML** | `POST /scouting/search`, `POST /scouting/report` | Public | Natural-language query -> Gemini/fallback JSON extraction -> deterministic rank -> grounded Markdown brief. |
| **Scouting AI & ML** | `GET /scouting/similar/{player_id}`, `GET /scouting/undervalued` | Public | Position-subspace Cosine Similarity tactical twins and Random Forest value-gap detection. |
| **Profiles** | `GET /profiles`, `POST /profiles`, `GET/PUT/DELETE /profiles/{id}`, `POST /profiles/{id}/run` | Bearer | User-scoped CRUD and one-click re-execution of saved scouting weight formulas. |
| **Shortlists** | `GET /shortlist`, `POST /shortlist`, `DELETE /shortlist/{shortlist_id}` | Bearer | User-scoped player bookmarking with analyst scouting notes. |
| **Registry** | `GET /stats`, `GET /stats/{position_group}` | Public | Exposes the 25 allowlisted `StatRegistry` metrics dynamically to client UIs. |

---

## IV. Data Engineering & 2026 Asset Calibration Pipeline

### A. Real-Player Corpus Composition & Empirical Statistics

Rather than training and evaluating on synthetic random players, BANANAS ingests **3,000 authentic professional players** (`backend/app/data/ingest_real_players.py`) anchored in `players_fifa23.csv` and systematically calibrated to **2025/2026 football reality**: transferring players to current clubs (e.g., Kylian Mbappé to Real Madrid CF), advancing biological ages (`+3 years`), updating age-curve market valuations, and inserting **2024–2026 breakout superstars** (e.g., Lamine Yamal, Cole Palmer, Pau Cubarsí, Kobbie Mainoo, Viktor Gyökeres, João Neves, Endrick, Arda Güler, Michael Olise, Bradley Barcola, Nico Williams, Benjamin Šeško).

Direct inspection of the live production SQLite database (`scout.db`) confirms the exact empirical dataset characteristics reported in Table III.

| Dataset Metric | Verified Database Measurement |
| :--- | :--- |
| **Total Players / Season Rows / Valuations** | `3,000` / `3,000` / `3,000` |
| **Unique Football Clubs** | `388` |
| **Positional Distribution** | Midfielder: `1,227` (`40.90%`) · Defender: `940` (`31.33%`) · Forward: `541` (`18.03%`) · Goalkeeper: `292` (`9.73%`) |
| **Primary League Distribution** | Premier League (`503`) · La Liga (`366`) · Serie A (`307`) · Bundesliga (`263`) · Ligue 1 (`260`) · Liga Portugal (`77`) · Eredivisie (`64`) · Other European/World (`1,106`) |
| **Age Distribution (Years)** | Min: `18` · Max: `47` · Mean: `30.29` |
| **Market Value Distribution (EUR)** | Min: `€2,000,000` · Max: `€200,000,000` · Mean: `€12,831,191.65` |
| **Highest-Valued Database Assets** | Vinícius Jr. (`€200M`), Erling Haaland (`€200M`), Jude Bellingham (`€180M`), Kylian Mbappé (`€180M`), Lamine Yamal (`€180M`), Phil Foden (`€150M`), Bukayo Saka (`€140M`) |
| **Portrait Image Coverage** | `2,344` Wikimedia Commons (`78.13%`) + `656` UI Avatars (`21.87%`) = `3,000 / 3,000` (`100.00%`) |

### B. ETL Sanitation & Per-90 Standardization

During ingestion (`backend/app/data/etl.py`), records undergo strict programmatic sanitization before insertion:
- Duplicate `player_id` keys are dropped; invalid or missing `position_group` values outside `{goalkeeper, defender, midfielder, forward}` are discarded.
- Biological ages are bounded to $[15, 45]$ at base ingestion (expanding to $[18, 47]$ post `+3` year temporal calibration in `ingest_real_players.py`); negative minutes or valuations are clamped to `0`.
- Rate statistics (`goals_per_90`, `assists_per_90`, `xg_per_90`, `xa_per_90`, `key_passes_per_90`, `progressive_passes_per_90`, `progressive_carries_per_90`, `tackles_per_90`, `interceptions_per_90`, `crosses_per_90`) are derived as $\text{stat\_per\_90} = \frac{\text{raw\_total} \times 90}{\text{minutes\_played}}$ for non-zero minutes.

### C. Concurrent Real Internet Player Portrait Pipeline (`fetch_player_images.py`)

Legacy football CSV datasets store SoFIFA CDN image links (`cdn.sofifa.net`) that return `HTTP 403 Forbidden` to browser clients due to anti-hotlink Cloudflare restrictions. To restore 100% authentic visual recognition across all player cards, search tables, and scouting modals, `backend/app/data/fetch_player_images.py` executes a multi-pass concurrent resolution pipeline:
1. **Batch Wikipedia Querying:** Queries the MediaWiki Action API (`prop=pageimages&pithumbsize=250&redirects=1`) in batches of **50 player titles** across **8 concurrent worker threads**.
2. **Disambiguation Pass:** Unmatched titles are retried with `"<Name> (footballer)"`, followed by a targeted MediaWiki full-text search fallback (`srsearch`) verifying non-placeholder photographic thumbnails.
3. **Deterministic Fallback & Persistence:** `2,344` players matched verified Wikimedia Commons portraits (`thumb.wikimedia.org`). The remaining `656` players received crisp internet-hosted monogram portraits via `ui-avatars.com` themed in Bananas Midnight Gold (`background=0f172a&color=facc15`). All `3,000` URLs are cached in `backend/app/data/player_images.json` so fresh container builds bootstrap without external API rate limits, supplemented by an inline SVG `onerror` shield in the frontend.

---

## V. Mathematical Models & Algorithmic Methodology

### A. Deterministic Multi-Criteria Scoring Engine (`scoring_engine.py`)

The core ranking mechanism implements Multi-Attribute Utility Theory (MAUT) strictly over the **25 allowlisted metrics** in `StatRegistry` (`stat_registry.py`):
- **Attacking & Expected Threat:** `goals`, `goals_per_90`, `assists`, `assists_per_90`, `xg`, `xg_per_90`, `xa`, `xa_per_90`, `shot_accuracy` (`shots_on_target_pct`)
- **Passing & Progression:** `passing` (`passes_completed_pct`), `key_passes` (`key_passes_per_90`), `progressive_passing` (`progressive_passes_per_90`), `through_balls`, `long_balls` (`long_balls_completed_pct`), `crosses` (`crosses_per_90`)
- **Ball Carrying:** `progressive_carries` (`progressive_carries_per_90`), `dribbles` (`dribbles_completed`), `dribble_success` (`dribbles_completed_pct`)
- **Defending & Physicality:** `tackles` (`tackles_per_90`), `interceptions` (`interceptions_per_90`), `aerial` (`aerial_duels_won_pct`)
- **Profile, Discipline & Cost:** `age` (`direction="lower"`), `value` (`market_value_eur`, `direction="lower"`), `discipline` (`yellow_cards`, `direction="lower"`), `minutes` (`minutes_played`, `direction="higher"`)

Given a filtered cohort of $N$ eligible players and positive user weights $\{w_1, \dots, w_k\}$ with zero-weight terms pruned and remaining weights normalized such that $\sum_{i=1}^{k} w_i = 1.0$, the engine executes three deterministic steps:

**Step 1 — Scale Normalization ($[0, 100]$):**  
Two mutually selectable scaling operators are supported:
- *Min-Max Linear Scaling (Default):* Preserves proportional gaps between values. Let $V_{\text{valid}} = \{v_j \mid v_j \neq \text{None}\}$.
  $$\text{norm}_{\text{minmax}}(x_j) = \begin{cases} 0.0, & \text{if } x_j = \text{None} \\ 50.0, & \text{if } \max(V_{\text{valid}}) = \min(V_{\text{valid}}) \\ \dfrac{x_j - \min(V_{\text{valid}})}{\max(V_{\text{valid}}) - \min(V_{\text{valid}})} \times 100, & \text{otherwise} \end{cases}$$
- *Percentile Rank Scaling (Outlier-Resistant):* Neutralizes extreme statistical skew using mid-rank ties:
  $$\text{norm}_{\text{pct}}(x_j) = \frac{|\{v \in V_{\text{valid}} : v < x_j\}| + 0.5 \cdot (|\{v \in V_{\text{valid}} : v = x_j\}| - 1)}{|V_{\text{valid}}| - 1} \times 100$$
  (yielding `50.0` when $|V_{\text{valid}}| = 1$, and `0.0` for missing values).

**Step 2 — Directional Inversion:**  
For cost or youth-preference attributes (`age`, `value`, `discipline`) where `direction == "lower"`, scores are inverted (preserving `0.0` when missing so absent data is never artificially rewarded as youthful or free):
$$\text{adj}_i(x_j) = \begin{cases} 100.0 - \text{norm}_i(x_j), & \text{if direction}_i = \text{"lower"} \text{ and } x_j \neq \text{None} \\ \text{norm}_i(x_j), & \text{otherwise} \end{cases}$$

**Step 3 — Composite Utility & Explainability Audit:**  
$$\text{TotalScore}(j) = \sum_{i=1}^{k} w_i \cdot \text{adj}_i(x_{j,i}) \in [0, 100]$$
Each player object emits complete `StatContribution` provenance (`stat_name`, `raw_value`, `normalised_value`, `weight`, `weighted_score`) and a `data_coverage` ratio ($\frac{\text{non-null weighted metrics}}{k}$). Ties are broken deterministically in Python (`sort(key=lambda s: (-s.total_score, -s.data_coverage, s.player_id))`).

### B. Supervised Machine Learning Market Valuation Model (`ml_service.py`)

To systematically flag mispriced recruitment opportunities (*"Moneyball"* inefficiencies), `ValuePredictionModel` (`backend/app/services/ml_service.py`) formulates fair-market transfer valuation as a supervised regression task over **18 engineered features**:
- **16 Continuous Features:** `age`, `minutes_played`, `goals`, `assists`, `goals_per_90`, `assists_per_90`, `xg_per_90`, `xa_per_90`, `passes_completed_pct`, `key_passes_per_90`, `progressive_passes_per_90`, `progressive_carries_per_90`, `tackles_per_90`, `interceptions_per_90`, `aerial_duels_won_pct`, `dribbles_completed` (with missing entries zero-filled and continuous columns standardized via `StandardScaler`).
- **2 Label-Encoded Categorical Features:** `position_group`, `league`.

Because professional football market valuations exhibit extreme positive right-skew spanning two orders of magnitude (€2M to €200M), training directly in raw EUR would disproportionately bias tree splits toward €100M+ outliers. Accordingly, the target variable is log-compressed prior to training and inverted during inference:
$$y_{\text{train}} = \ln(1 + V_{\text{EUR}}), \qquad \hat{V}_{\text{EUR}} = \max\!\left(0,\; \exp(\hat{y}) - 1\right)$$

The model instantiates `RandomForestRegressor` with `n_estimators=200`, `max_depth=15`, `min_samples_split=5`, `min_samples_leaf=2`, `random_state=42`, and `n_jobs=-1`, serialized via `joblib` to `backend/ml_models/value_model.joblib`. Undervaluation is quantified by the positive predicted **Value Gap**:
$$\Delta V = \hat{V}_{\text{EUR}} - V_{\text{actual}}, \qquad \Delta V_{\%} = \frac{\hat{V}_{\text{EUR}} - V_{\text{actual}}}{V_{\text{actual}}} \times 100$$

### C. Position-Subspace Statistical Similarity Engine (`similarity_service.py`)

Rather than computing similarity blindly over identical feature columns for strikers and defenders, `SimilarityService` projects each player into a curated positional subspace (`SIMILARITY_FEATURES_BY_POSITION`):
- **`forward` (7D):** `goals_per_90`, `xg_per_90`, `assists_per_90`, `xa_per_90`, `key_passes_per_90`, `progressive_carries_per_90`, `shots_on_target_pct`
- **`midfielder` (8D):** `passes_completed_pct`, `key_passes_per_90`, `progressive_passes_per_90`, `progressive_carries_per_90`, `tackles_per_90`, `interceptions_per_90`, `goals_per_90`, `assists_per_90`
- **`defender` (6D):** `tackles_per_90`, `interceptions_per_90`, `aerial_duels_won_pct`, `passes_completed_pct`, `progressive_passes_per_90`, `progressive_carries_per_90`
- **`goalkeeper` (4D):** `passes_completed_pct`, `long_balls_completed_pct`, `minutes_played`, `age`

Each feature column within the target position group is standardized via z-score normalization ($z = \frac{x - \mu}{\max(\sigma, 10^{-8})}$), normalized to unit $L_2$ length, and compared via vector dot product:
$$\text{Similarity}(\mathbf{a}, \mathbf{b}) = \frac{\mathbf{a} \cdot \mathbf{b}}{\|\mathbf{a}\|_2 \|\mathbf{b}\|_2}$$
This isolates *playing style ratios* independently of minute totals, identifying tactical replacements across clubs and leagues, supplemented by explicit feature-by-feature comparison deltas on returned twins.

### D. Guarded Async Generative AI Orchestration (`llm_service.py`)

Traditional synchronous LLM SDK calls frequently hang ASGI worker threads during upstream rate-limits. `LLMService` (`backend/app/services/llm_service.py`) resolves this via four resilience mechanisms:
1. **Non-Blocking Async REST Transport:** Executes direct HTTP `POST` calls over `httpx.AsyncClient` to `generativelanguage.googleapis.com/v1beta/models/{model}:generateContent` targeting `gemini-3.6-flash`, automatically cascading across `gemini-3.8-flash`, `gemini-3.7-flash`, `gemini-2.5-flash`, and `gemini-flash-latest` on HTTP `404`/`429`/`503`.
2. **Bounded Timeout SLAs:** Strict wall-clock bounds (`4.0s` for NL query parsing; `7.0s` for executive dossier synthesis) ensure no UI search can stall indefinitely.
3. **Structured JSON Containment:** Natural-language prompts request `responseMimeType: "application/json"` to extract solely `(filters, weights, normalisation_method, interpretation)`. All returned keys are validated against `StatRegistry` before entering `ScoringEngine`.
4. **Domain-Specific Fallback Recovery:** If `GEMINI_API_KEY` is absent or upstream APIs fail, `_fallback_parse()` maps natural-language football aliases (e.g., `striker` -> `forward`, `cb` -> `defender`, `cdm`/`cam`/`cm` -> `midfielder`, `under €20M` -> `max_market_value: 20000000`, `u23`/`young` -> `max_age: 23`) into valid scoring configurations, ensuring `100%` search uptime.

---

## VI. Experimental Setup & Quantitative Evaluation

### A. Market Valuation Model Evaluation

The supervised valuation model was trained and evaluated using an **80/20 stratified-random train/test split** (`train_size = 2,400`, `test_size = 600`, `random_state = 42`) persisted in `backend/ml_models/metrics.json`. Quantitative evaluation metrics are summarized in Table IV.

| Evaluation Metric | Observed Value | Interpretation |
| :--- | :--- | :--- |
| **Training / Test Corpus Split** | `2,400` / `600` (`3,000` total) | Evaluated on unseen held-out professional footballers. |
| **Coefficient of Determination ($R^2$)** | **`0.6648`** | Explains 66.48% of valuation variance solely from match performance, age, position, and league—without contract length, agent leverage, or commercial shirt-sales metadata. |
| **Mean Absolute Error (MAE)** | **`€4,287,060.30`** | Average absolute pricing discrepancy across a €2M–€200M market span (~33% of mean valuation `€12.83M`). |
| **Root Mean Squared Error (RMSE)** | **`€11,119,938.08`** | Reflects heavy tail variance driven by generational superstars valued at €140M–€200M whose brand/potential premiums exceed linear statistical extrapolations. |

### B. Complete 18-Feature Importance Attribution

Table V reports the complete Mean Decrease in Impurity (MDI) feature importance distribution recorded in `backend/ml_models/metrics.json`.

| Rank | Engineered Feature | Importance | Rank | Engineered Feature | Importance |
| :---: | :--- | :---: | :---: | :--- | :---: |
| **1** | `age` | **`0.3204` (`32.04%`)** | **10** | `goals_per_90` | `0.0226` (`2.26%`) |
| **2** | `progressive_passes_per_90` | **`0.1350` (`13.50%`)** | **11** | `xg_per_90` | `0.0216` (`2.16%`) |
| **3** | `tackles_per_90` | **`0.0942` (`9.42%`)** | **12** | `key_passes_per_90` | `0.0185` (`1.85%`) |
| **4** | `passes_completed_pct` | **`0.0939` (`9.39%`)** | **13** | `goals` | `0.0092` (`0.92%`) |
| **5** | `dribbles_completed` | **`0.0861` (`8.61%`)** | **14** | `assists` | `0.0057` (`0.57%`) |
| **6** | `progressive_carries_per_90` | **`0.0661` (`6.61%`)** | **15** | `assists_per_90` | `0.0039` (`0.39%`) |
| **7** | `minutes_played` | **`0.0529` (`5.29%`)** | **16** | `xa_per_90` | `0.0028` (`0.28%`) |
| **8** | `interceptions_per_90` | **`0.0367` (`3.67%`)** | **17** | `position_group` | `0.0017` (`0.17%`) |
| **9** | `aerial_duels_won_pct` | **`0.0285` (`2.85%`)** | **18** | `league` | `0.0000` (`0.00%`) |

**Empirical Insight:** Consistent with modern football economics, **biological age (`32.04%`)** dominates transfer valuation by encoding future resale optionality and remaining peak contract years, followed closely by **ball progression (`progressive_passes_per_90` `13.50%` + `progressive_carries_per_90` `6.61%` = `20.11%`)**, **defensive pressing (`tackles_per_90` `9.42%`)**, **technical retention (`passes_completed_pct` `9.39%`)**, and **1v1 ball beating (`dribbles_completed` `8.61%`)**. Notably, raw label-encoded `league` registers `0.0000` importance in tree splits because per-90 technical metrics capture player quality more continuously across the top-8 divisions than coarse integer category codes.

### C. Worked Mathematical Benchmark Verification

To guarantee algorithmic reproducibility, `backend/tests/test_scoring_engine.py` mathematically verifies the three-player reference benchmark (`Rahul`: age `21`, passing `78%`, value `€8M`; `Marco`: age `29`, passing `88%`, value `€25M`; `Diego`: age `24`, passing `82%`, value `€12M`):
- **Min-Max Normalized & Inverted Profiles:** `Rahul` `[passing: 0.0, age: 100.0, value: 100.0]`, `Marco` `[passing: 100.0, age: 0.0, value: 0.0]`, `Diego` `[passing: 40.0, age: 62.5, value: 76.47]`.
- **Formula A (Balanced Youth Recruitment — 40% passing, 30% age, 30% value):** `Rahul = 60.0` (Rank 1) > `Diego ≈ 57.7` (Rank 2) > `Marco = 40.0` (Rank 3).
- **Formula B (Win-Now Peak Passing — 80% passing, 10% age, 10% value):** `Marco = 80.0` (Rank 1) > `Diego ≈ 45.9` (Rank 2) > `Rahul = 20.0` (Rank 3).

### D. Automated Verification & Live Cloud Telemetry

All automated unit, mathematical, security, and API integration tests were executed post-build via `pytest tests -q`:
- **Test Suite Execution:** **`50 passed, 0 failed`** (`50 tests collected`, `100% pass rate`, executed in `22.04s`). Coverage includes Min-Max/Percentile edge cases (identical values, missing `None`, single-player cohorts), weight validation, SQL injection payload rejection, schema boundary validation (`top=999999` rejected `422`), negative weight rejection, JWT auth lifecycles, NL scouting search, similarity, and undervalued endpoints.
- **TypeScript & Production Bundle Verification:** `vercel-frontend/` passed `tsc --noEmit` and `npm.cmd run build` (`Next.js 16.4.6` Turbopack) with zero errors.
- **Live Cloud Verification:**
  - **Render Backend (`https://bananas-football-scout.onrender.com`):** Verified live `GET /health` (`{"status":"healthy","players_in_db":3000}`) and `GET /scouting/ai-status` (`{"connected":true,"model":"gemini-3.6-flash","provider":"Google Gemini","mode":"Live Generative AI"}`).
  - **Vercel Frontend (`https://bananas-scout.vercel.app`):** Verified public unauthenticated access (`ssoProtection.enabled = false`) returning `HTTP 200` on `/` and `/api/bananas/health` (`{"status":"healthy","players_in_db":3000}`).

---

## VII. Security Engineering & Zero-Hallucination Guardrails

1. **Cryptographic Authentication (`auth.py`):** Analyst passwords are hashed via native `bcrypt.gensalt()` with explicit 72-byte UTF-8 boundary enforcement. Session access relies on stateless `HS256` JWT bearer tokens validated on protected mutations (`/profiles`, `/shortlist`, `/auth/me`).
2. **Row-Level Ownership Scoping:** Every query against `scouting_profiles` and `shortlists` filters simultaneously on entity ID *and* `user_id == current_user.user_id`, eliminating Insecure Direct Object Reference (IDOR) cross-tenant leaks.
3. **StatRegistry Allowlist Anti-Injection:** User-submitted weight dictionaries never touch SQL directly; unwhitelisted keys raise explicit validation rejections (`HTTP 400`), thwarting dynamic-column SQL injection.
4. **LLM Containment:** Even if prompted adversarially, Gemini can influence only JSON filter bounds and weights—it cannot mutate SQL rows, alter normalized math, or inject unverified player statistics into numeric scores.

---

## VIII. Interactive User Experience & Reconciliation with Preliminary Artifacts

### A. Gamified Dual-Frontend User Experience

Both `frontend/` (classic SPA mounted at `/dashboard/`) and `vercel-frontend/` (`bananas-scout.vercel.app`) deliver a dark stadium-inspired design system (`#090d16` Midnight Pitch, `#facc15` Electric Banana Gold, `#10b981` Pitch Emerald) anchored by five interactive workspaces: **Natural Language Scout**, **Formula Builder**, **Undervalued Detector**, **Player Database**, and **Shortlists & Profiles**. To counter spreadsheet fatigue, opening the interface launches a skippable **Cartoon Kickoff Intro** (`#7` passing to Captain Banana `#10` who strikes past a diving goalkeeper into a rippling net with `GOOOAAAL!!`), followed during live queries by an animated **Mascot Telemetry Stage** cycling scout status cues while real-time API inference completes. Verified internet portraits (`Avatar` / `renderPlayerAvatar`) render uniformly across all tables, radar modals, and shortlists.

### B. Verification & Reconciliation Against Preliminary Presentation Deck

Per engineering governance, the earlier 10-slide presentation artifact (`bananasfinal_(1).pptx`) was audited against live repository code and `scout.db` telemetry, yielding three concrete refinements reflected in this final report:
1. **Deployment & Architecture Update:** While the preliminary deck depicted a single presentation layer backed by generic "PostgreSQL/SQLite", the finalized production platform implements SQLAlchemy 2.0 over **SQLite (`scout.db`, 7 tables)** powering a **dual-frontend architecture** culminating in a decoupled **Next.js 16 Vercel cloud application** proxying to **Render**.
2. **Exact Valuation Alignment:** The preliminary slide summary cited Lamine Yamal at `€200M`; direct database verification confirms Lamine Yamal is calibrated at **`€180M`** alongside Jude Bellingham (`€180M`) and Kylian Mbappé (`€180M`), with Vinícius Jr. and Erling Haaland at the `€200M` ceiling (`scout.db` & `ingest_real_players.py`).
3. **Dataset Hygiene Audit:** Inspecting raw database records surfaced `19` fictional crossover entries under club `"AFC Richmond"` inherited from EA SPORTS FIFA 23 source rosters (`ingest_real_players.py` L69)—documented openly below as a threat to validity rather than omitted.

---

## IX. Limitations, Threats to Validity & Future Scope

### A. Verified Limitations & Threats to Validity

1. **Unmodeled Qualitative Intangibles:** Performance tables cannot measure dressing-room leadership, tactical adaptability under high-press coaches, injury medical history, or contract release-clause dynamics.
2. **Absence of Cross-League Elo Strength Weighting:** While per-90 rates normalize match minutes, goals or progressive passes accumulated in the Eredivisie are currently weighted identically to equivalent output in the Premier League unless the user explicitly applies a league filter.
3. **Temporal Calibration & Mean-Age Drift:** Applying a uniform `+3 year` progression step over legacy FIFA 23 base rosters pushed the corpus age bounds to `[18, 47]` with a relatively high mean age of `30.29 years` across all `3,000` records, despite fresh U21 breakout injections.
4. **Legacy Crossover Records:** `19` fictional `"AFC Richmond"` entities remain present in the ingested CSV club mapping (`LEAGUE_MAP`), requiring explicit exclusion in strict empirical scouting studies.
5. **High-End Valuation Variance ($\text{RMSE} = €11.12\text{M}$):** Purely statistical features under-predict extreme commercial/age-upside premiums on €150M+ global superstars relative to €5M–€30M squad players.

### B. Future Scope

1. **UEFA / Opta League Coefficient Weighting:** Multiply per-90 offensive and progressive metrics by dynamic league Elo strength indices prior to cross-league Min-Max/Percentile aggregation.
2. **Longitudinal 3-Year Career Trajectories:** Expand `player_season_stats` from single-season snapshots (`2025-2026`) into multi-season vectors to model year-over-year acceleration curves rather than static form.
3. **Corpus Hygiene Filtering & Live Event Feeds:** Strip fictional crossover clubs at ETL ingest and connect scheduled GitHub/Cron jobs to licensed Opta or StatsBomb event-stream APIs.
4. **PostgreSQL + `pgvector` Scale Migration:** Upgrade SQLite persistence to managed PostgreSQL with vector indexing when scaling beyond 50,000 global players and multi-club team workspaces.

---

## X. Conclusion

**BANANAS** demonstrates that transparent deterministic decision theory, classical supervised machine learning, vector similarity, and guarded generative AI can coexist in a single production system without sacrificing mathematical auditability or interactive responsiveness. By strictly confining Google Gemini (`gemini-3.6-flash`) to semantic intent extraction and grounded reporting while reserving candidate ranking for an allowlisted, unit-tested MAUT `ScoringEngine`, BANANAS eliminates LLM arithmetic hallucinations while preserving conversational ease of use. Backed by **3,000 calibrated 2025/2026 footballers**, **100% portrait coverage**, an **$R^2 = 0.6648$ valuation detector**, **50/50 passing automated tests**, and live dual-cloud deployment across **Vercel** and **Render**, the platform establishes a rigorous, reproducible blueprint for modern football recruitment intelligence.

---

## References

1. **BANANAS Source Repository:** `https://github.com/thanveer08/scout` (Core engine: `backend/app/services/scoring_engine.py`, `stat_registry.py`, `ml_service.py`, `similarity_service.py`, `llm_service.py`).
2. **Supervised Model Evaluation Log:** `backend/ml_models/metrics.json` (Trained `RandomForestRegressor` metrics, `train_size=2400`, `test_size=600`, 18 MDI feature importances).
3. **Player Corpus & Visual Pipeline:** `backend/app/data/ingest_real_players.py`, `backend/app/data/etl.py`, `backend/app/data/fetch_player_images.py`, `backend/app/data/player_images.json` (3,000 players, Wikimedia Commons MediaWiki Action API & UI Avatars).
4. **Automated Verification Suite:** `backend/tests/test_scoring_engine.py`, `backend/tests/test_api.py` (`50 passed, 0 failed` via `pytest`).
5. **Cloud Infrastructure & Proxy Layer:** `Dockerfile`, `render.yaml`, `vercel-frontend/app/api/bananas/[...path]/route.ts`, `vercel-frontend/lib/bananasApi.ts`, deployed live at `https://bananas-scout.vercel.app` and `https://bananas-football-scout.onrender.com`.
6. **Preliminary Reference Deck:** `bananasfinal_(1).pptx` (Initial 10-slide presentation reviewed and reconciled against production implementation).
