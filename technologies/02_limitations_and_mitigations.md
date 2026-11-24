# Platform Limitations, Edge Cases & Engineering Mitigations

Every honest, production-ready engineering architecture must acknowledge its boundaries. The **AI Scout** platform is designed with an explicit philosophy of transparent risk disclosure and engineered safeguards.

---

## 1. Domain & Statistical Limitations

### 1.1 The "Sample Size / Per-90 Distortion" Limitation
- **The Issue**: A young substitute playing 90 total minutes who scores 2 goals has a `goals_per_90` rate of `2.00`. An elite starter playing 3,000 minutes with 25 goals has a rate of `0.75`. Ranking purely on rate stats without playing time controls elevates unproven fringe players.
- **Our Mitigation**:
  - Compulsory `min_minutes` filter default (e.g. 600–900 minutes minimum).
  - Explicit `data_coverage` and appearance counts returned in all payload responses.
  - UI visual indicators highlighting low minute counts in red/amber.

### 1.2 The "Tactical System / Team Style Bias" Limitation
- **The Issue**: A central defender in a possession-dominant team (e.g. Manchester City) will average 80 passes per match and 1 tackle because their team controls 70% of the ball. A defender in a low-block team (e.g. Everton) will average 15 passes and 6 tackles. Comparing their raw numbers directly misrepresents their intrinsic individual quality.
- **Our Mitigation**:
  - Position group and league-aware filtering.
  - Inclusion of percentile normalisation which evaluates players within their immediate peer competition.
  - Explicit caveat warnings in AI scouting reports advising scouts to adjust for tactical possession context.

### 1.3 The "Right-Tail Outlier Compression" (Min-Max Limitation)
- **The Issue**: In Min-Max normalisation $\frac{x - \min}{\max - \min} \times 100$, an extreme statistical outlier (e.g. Erling Haaland scoring 36 goals or Lionel Messi registering 20 assists) expands the denominator dramatically, squashing the remaining 99% of the league into a compressed low-score bracket.
- **Our Mitigation**:
  - Implementation of **Percentile-Rank Normalisation** as an optional or default toggle. In percentile ranking, each player is scored based on the percentage of peers they surpass, making the distribution uniform and immune to outlier skew.

---

## 2. Machine Learning Model Limitations

### 2.1 The "Market Value ≠ True Talent" Fallacy
- **The Issue**: Machine learning models predicting market value learn historical pricing patterns, not biological football talent. Market value is distorted by contract length, commercial nationality, agent relationships, and club wealth.
- **Our Mitigation**:
  - The model output is strictly labeled as a **"Screening Signal"**, never as a definitive valuation or talent oracle.
  - The feature importance breakdown is surfaced to explain *why* the model made its estimation (e.g. "Valuation influenced 35% by age, 25% by progressive carries").

### 2.2 Lack of Longitudinal Multi-Season Trajectories
- **The Issue**: In the initial reference scope, models evaluate single-season matrices (2025/26). A player having a one-season purple patch (a sudden, unsustainable spike in conversion rate) might appear overvalued or undervalued without multi-year regression to the mean.
- **Our Mitigation**:
  - Our database schema is pre-architected with `player_season_stats` and `player_valuations` as multi-season child tables, ready to ingest 5+ years of historical seasons without schema changes.

---

## 3. Generative AI & LLM Limitations

### 3.1 Potential for Hallucination in Free-Text Prompts
- **The Issue**: Standard LLMs frequently invent statistics (e.g. "Player X scored 14 goals last season" when they only scored 3) to sound authoritative.
- **Our Mitigation**:
  - **Zero-Hallucination Pipeline**: The LLM is **never allowed to retrieve or calculate numbers**. The Python scoring engine calculates deterministic numbers and feeds them into the prompt. The LLM is strictly constrained to narrative synthesis.
  - **Schema Coercion**: Output from the LLM during search intent parsing is validated through Pydantic and checked against the `StatRegistry` allowlist. Unrecognized metrics are dropped immediately.

### 3.2 External API Outage / Network Latency
- **The Issue**: Cloud LLM APIs (Gemini, OpenAI) can suffer network timeouts, rate limit throttling, or service downtime.
- **Our Mitigation**:
  - **Autonomous Fallback Parser**: If the Gemini API call throws an exception or the API key is absent, the system instantly engages its local regex domain parser and template generator. The application never crashes.

---

## 4. Engineering & Infrastructure Limitations

### 4.1 SQLite Single-Writer Lock
- **The Issue**: SQLite locks the database file during write transactions. While it handles thousands of concurrent read queries effortlessly, hundreds of simultaneous write operations (e.g. mass user registrations) will encounter database lock contention.
- **Our Mitigation**:
  - The database layer is decoupled using SQLAlchemy ORM. Switching to enterprise PostgreSQL requires changing only the `DATABASE_URL` connection string in `.env`.

---

## 5. Summary Table of Mitigations

| Threat / Limitation | Severity | Architectural Mitigation Implemented |
| :--- | :--- | :--- |
| **SQL Injection** | Critical | Strict Stat Registry allowlist + SQLAlchemy parameterised queries |
| **LLM Number Hallucination** | High | Deterministic Python scoring; LLM only formats retrieved numbers |
| **Division by Zero (Min-Max)** | Medium | Automatic zero-spread check awarding neutral 50.0 points |
| **Small Sample Distortion** | High | Default minimum minutes threshold + coverage reporting |
| **Outlier Skew** | Medium | Dual-engine normalisation (Min-Max + Percentile-Rank) |
| **Offline Execution** | Medium | Local regex fallback parser + synthetic mock data seeding |
