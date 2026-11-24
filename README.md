# ⚽ AI Scout — Football Scouting & Intelligence Platform

> **AI-Powered Multi-Criteria Player Discovery, Machine Learning Valuation Modeling, and Evidence-Grounded Tactical Reporting**

[![Python Version](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.14-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-009688.svg?logo=fastapi)](https://fastapi.tiangolo.com)
[![Pydantic v2](https://img.shields.io/badge/Pydantic-v2.5-e92063.svg)](https://docs.pydantic.dev/)
[![Scikit-Learn](https://img.shields.io/badge/scikit--learn-Random%20Forest-orange.svg)](https://scikit-learn.org/)
[![Docker](https://img.shields.io/badge/docker-ready-2496ed.svg?logo=docker)](https://www.docker.com/)

---

## 📖 Executive Summary
**AI Scout** is a sports intelligence platform engineered to modernize football recruitment. Traditional scouting workflows force analysts to navigate rigid, static leaderboards or wrestle with manually configured spreadsheets.

AI Scout bridges natural language coaching intent with deterministic multi-criteria mathematics and machine learning:
1. **Natural Language Scouting**: A user asks: *"Find an affordable young central midfielder who excels at progressive passing and can contribute defensively under €20M."*
2. **Intent & Schema Compiler**: Gemini LLM translates the query into validated mathematical weights and allowlisted database filters.
3. **Deterministic Scoring Engine**: Normalises incompatible metrics (Min-Max / Percentile) and computes an auditable score with per-stat point contributions.
4. **Machine Learning Value Screener**: A trained **RandomForestRegressor** compares model-estimated fair market value against current valuations to flag market pricing inefficiencies.
5. **Vector Similarity Matching**: High-dimensional **Cosine Similarity** uncovers tactical doppelgängers and replacement candidates.
6. **Evidence-Grounded Dossiers**: Produces professional scouting reports grounded strictly in retrieved database records with a zero-hallucination policy.

---

## 🏛️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                       WEB DASHBOARD                         │
│   • Natural Language Prompt Box   • Custom Weight Sliders   │
│   • Multi-Axis Radar Footprints   • Similar Player Matcher  │
│   • Undervalued ML Inefficiency   • Shortlists & Profiles   │
└──────────────────────────────┬──────────────────────────────┘
                               │ HTTP REST JSON
┌──────────────────────────────▼──────────────────────────────┐
│                    FASTAPI BACKEND ROUTERS                  │
│   /rank         /players       /stats       /scouting       │
│   /auth         /profiles      /shortlist   /health         │
└───────┬──────────────────────┬──────────────────────┬───────┘
        │                      │                      │
┌───────▼──────────────┐┌──────▼──────────────┐┌──────▼──────────────┐
│  SCORING ENGINE      ││ ML & SIMILARITY     ││ LLM SERVICE         │
│ • Stat Registry      ││ • Random Forest     ││ • Gemini 2.0 Flash  │
│ • Min-Max Scaling    ││ • Cosine Similarity ││ • Zero Hallucination│
│ • Percentile Rank    ││ • Value Gap Screener││ • Offline Fallback  │
└───────┬──────────────┘└──────┬──────────────┘└──────┬──────────────┘
        │                      │                      │
┌───────▼──────────────────────▼──────────────────────▼───────┐
│               RELATIONAL DATABASE & ETL                     │
│   • SQLAlchemy 2.0 ORM  • SQLite / PostgreSQL               │
│   • 2,000 Players Across Top 5 European Leagues             │
└─────────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start (Single Command)

### Option 1: Native Local Run
```bash
# 1. Navigate to backend
cd backend

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start the server (ETL automatically seeds database on first boot!)
uvicorn app.main:app --reload --port 8000
```
- Open your browser to:
  - **Interactive Web App**: Open `frontend/index.html` in any browser!
  - **Interactive API Docs (Swagger)**: `http://localhost:8000/docs`
  - **ReDoc Documentation**: `http://localhost:8000/redoc`

### Option 2: Docker Compose (Production Setup)
```bash
docker compose up --build
```
The entire platform will launch at `http://localhost:8000`.

---

## 🧪 Automated Testing & Verification

Run the comprehensive pytest suite verifying normalisation, edge cases, and canonical worked examples:
```bash
pytest backend/tests/ -v
```

### Mathematical Benchmark Verification
Our test suite formally asserts the worked example from the project document:
- **Formula A** ($40\%$ Passing, $30\%$ Age, $30\%$ Value):
  - **Rahul**: 60.0 points (Rank #1)
  - **Diego**: 57.7 points (Rank #2)
  - **Marco**: 40.0 points (Rank #3)
- **Formula B** ($80\%$ Passing, $10\%$ Age, $10\%$ Value):
  - **Marco**: 80.0 points (Rank #1)
  - **Diego**: 45.9 points (Rank #2)
  - **Rahul**: 20.0 points (Rank #3)

---

## 📂 Project Repository Structure

```
ai-scout/
├── Dockerfile                   # Production container definition
├── docker-compose.yml           # Multi-service composition
├── README.md                    # Platform documentation (this file)
│
├── backend/
│   ├── requirements.txt         # Pinned production dependencies
│   ├── .env.example             # Environment template
│   ├── app/
│   │   ├── main.py              # FastAPI app & lifespan orchestrator
│   │   ├── config.py            # Pydantic BaseSettings
│   │   ├── database.py          # SQLAlchemy engine & session factory
│   │   ├── models/              # Relational database models (Player, Stats, User, Profile)
│   │   ├── schemas/             # Pydantic v2 validation contracts
│   │   ├── services/
│   │   │   ├── stat_registry.py # Allowlist & metric directional registry
│   │   │   ├── scoring_engine.py# Deterministic multi-criteria math core
│   │   │   ├── ml_service.py    # Random Forest market value model
│   │   │   ├── similarity_service.py # Cosine vector similarity matcher
│   │   │   └── llm_service.py   # Gemini API & offline fallback parser
│   │   ├── data/
│   │   │   ├── generate_mock_data.py # 2,000 player synthetic data generator
│   │   │   └── etl.py           # Clean, validate, and load pipeline
│   │   └── routers/             # Domain endpoints (rank, players, scouting, auth)
│   └── tests/
│       ├── test_scoring_engine.py # Mathematical proofs & edge cases
│       └── test_api.py          # End-to-end integration tests
│
├── frontend/
│   ├── index.html               # Semantic analytical UI dashboard
│   ├── style.css                # Dark-mode emerald palette
│   └── app.js                   # Reactive controller & Chart.js radar charts
│
├── code_explanation/            # 11 In-depth technical architecture breakdowns
│   ├── 01_config_and_database.md
│   ├── 02_data_models_and_schemas.md
│   ├── 03_stat_registry.md
│   ├── 04_scoring_engine.md
│   ├── 05_ml_market_value_model.md
│   ├── 06_similarity_service.md
│   ├── 07_llm_intelligence_service.md
│   ├── 08_mock_data_and_etl_pipeline.md
│   ├── 09_api_routers_and_endpoints.md
│   ├── 10_testing_suite.md
│   └── 11_frontend_architecture.md
│
├── technologies/                # Technical evaluation documentation
│   ├── 01_technologies_and_stack.md
│   ├── 02_limitations_and_mitigations.md
│   ├── 03_uses_and_real_world_applications.md
│   ├── 04_key_features_and_selling_points.md
│   └── 05_how_it_can_be_improved.md
│
└── project_info/                # Strategic project documentation
    ├── 01_executive_summary_and_problem_statement.md
    ├── 02_what_it_is_vs_what_is_not_in_it.md
    ├── 03_ai_positioning_decision_support_vs_oracle.md
    ├── 04_normalisation_comparison_minmax_vs_percentile.md
    └── 05_data_dictionary_and_metrics_reference.md
```

---

## ⚖️ License & Ethical Positioning
Developed for student evaluation and portfolio demonstration. AI Scout is an **AI-Assisted Decision Support Tool**, not an automated talent oracle. All market value models function as anomaly screening signals, requiring human verification before capital commitment.
