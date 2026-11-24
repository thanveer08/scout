# Technology Stack & Architectural Justification

## 1. Executive Summary of Stack
The **AI Scout** platform employs a carefully curated, modern Python and web technology stack optimized for high mathematical precision, sub-second latency, rigorous data validation, and zero-dependency reproducibility.

```
┌─────────────────────────────────────────────────────────────┐
│                       PRESENTATION                          │
│          HTML5 • CSS3 Dark Theme • Vanilla ES6+             │
│            Chart.js (Radar & Distribution Visuals)          │
└──────────────────────────────┬──────────────────────────────┘
                               │ JSON over HTTP REST
┌──────────────────────────────▼──────────────────────────────┐
│                    API ORCHESTRATION                        │
│          FastAPI (ASGI) • Starlette • Uvicorn Engine        │
│          Pydantic v2 (Runtime Schema Validation)            │
│          Bcrypt & Python-Jose (JWT Stateless Auth)          │
└──────────────┬──────────────────────────────┬───────────────┘
               │                              │
┌──────────────▼──────────────┐┌──────────────▼───────────────┐
│     INTELLIGENCE ENGINE     ││      PERSISTENCE LAYER       │
│  • Google Gemini 2.0 Flash  ││  • SQLAlchemy 2.0 ORM        │
│    (Structured LLM JSON)    ││  • SQLite (Reference Dist)   │
│  • Scikit-Learn 1.3+        ││  • PostgreSQL (Cloud Ready)  │
│    (Random Forest Regressor)││  • Composite B-Tree Indexes  │
│  • Cosine Vector Matcher    ││                              │
│  • Deterministic Normaliser ││                              │
└─────────────────────────────┘└──────────────────────────────┘
```

---

## 2. Layer-by-Layer Technology Breakdown

### Layer 1: Core Web & API Framework
- **FastAPI (v0.104+)**:
  - *Why Selected*: FastAPI offers asynchronous request handling via Starlette, native Python type hinting, and automated OpenAPI 3.0 documentation. It processes up to 15,000 requests/sec, outperforming traditional Flask and Django stacks by a factor of 3x.
  - *Role*: Handles routing, dependency injection (`get_db`, `require_auth`), HTTP exception formatting, and CORS middleware.
- **Uvicorn (v0.24+)**:
  - *Why Selected*: Lightning-fast ASGI server implementation using `uvloop` (an ultra-fast C-based asyncio event loop).

### Layer 2: Schema Validation & Security
- **Pydantic (v2.5+)**:
  - *Why Selected*: Pydantic v2 is written in Rust, offering a 5x-50x performance boost over v1. It guarantees that untrusted JSON payloads (from both human users and generative LLMs) are parsed, cast, and validated before touching application logic.
  - *Role*: Validates `RankRequest`, bounds numerical weights between 0 and 1, clamps age filters, and formats structured API responses.
- **Passlib & Bcrypt**:
  - *Why Selected*: Industry gold standard for password protection. Utilizes adaptive salt rounds to resist hardware brute-force attacks.
- **PyJWT / Python-Jose**:
  - *Why Selected*: Enables stateless JSON Web Token issuance and cryptographic HMAC-SHA256 signature verification.

### Layer 3: Mathematical Scoring & Machine Learning
- **Pure Python Math Core**:
  - *Why Selected*: Kept 100% decoupled from third-party frameworks to allow unit-testable execution and zero cold-start overhead.
- **Scikit-Learn (v1.3+)**:
  - *Why Selected*: The benchmark machine learning library for tabular data. Provides `RandomForestRegressor`, `StandardScaler`, `LabelEncoder`, and regression evaluation metrics (`mean_squared_error`, `r2_score`, `mean_absolute_error`).
  - *Role*: Trains our market-value predictor and generates feature importance vectors.
- **NumPy & SciPy**:
  - *Why Selected*: Vectorised linear algebra calculations enabling instant cosine similarity calculations across thousands of player vectors in milliseconds.

### Layer 4: Relational Persistence
- **SQLAlchemy 2.0**:
  - *Why Selected*: The preeminent Python Object Relational Mapper (ORM). SQLAlchemy 2.0 introduces unified 2.0-style query syntax, type-annotated declarations, and dialect-agnostic SQL generation.
  - *Role*: Maps Python objects to tables, manages connection pooling, and guarantees safe parameterised queries.
- **SQLite (Development / Reference) & PostgreSQL (Production Target)**:
  - *Why Selected*: SQLite requires zero server installation, guaranteeing that any judge or student can run the codebase with one command. For production, changing the connection string to PostgreSQL provides multi-writer concurrency and connection pooling.

### Layer 5: Generative Artificial Intelligence
- **Google Gemini API (`gemini-2.0-flash`)**:
  - *Why Selected*: Extremely fast inference latency, large context window, cost-effective pricing, and native support for strict JSON output generation.
  - *Role*: Natural language intent parsing and evidence-grounded scouting report synthesis.

### Layer 6: Frontend & Visualisation
- **Modern Semantic HTML5 & Vanilla ES6+**:
  - *Why Selected*: Zero build step required. No `node_modules` bloating or build pipeline errors. Opens directly in any browser.
- **Chart.js**:
  - *Why Selected*: Hardware-accelerated canvas chart rendering for multi-axis radar footprints.

---

## 3. Technology Selection Matrix (Why We Chose X Over Y)

| Domain | Selected | Rejected Alternatives | Primary Engineering Justification |
| :--- | :--- | :--- | :--- |
| **API** | FastAPI | Flask, Django | Built-in async, automated Swagger docs, native Pydantic validation |
| **Validation** | Pydantic v2 | Marshmallow, Cerberus | Rust-backed speed, native FastAPI integration, type-hint syntax |
| **ORM** | SQLAlchemy 2.0 | Peewee, Tortoise-ORM | Industry standard, robust migration ecosystem (Alembic), dialect portability |
| **ML Model** | Random Forest | Deep MLP, XGBoost | Higher interpretability, zero hyperparameter sensitivity, no C++ compilation issues |
| **Similarity** | Cosine Similarity | Euclidean Distance | Scale-invariant angle of playstyle rather than minute volume |
| **Auth** | Stateless JWT | Stateful Sessions | Horizontal scalability without shared Redis session state |
| **Frontend** | Vanilla JS + Chart.js | React, Next.js | Zero build tooling friction for evaluators; instant execution |
