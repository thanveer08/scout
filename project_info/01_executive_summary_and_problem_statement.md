# Executive Summary & Formal Problem Statement

## 1. Executive Summary
**AI Scout** is an artificial intelligence-powered football scouting and intelligence platform engineered to transform how football clubs, scouts, sports analysts, and football enthusiasts discover, evaluate, and recruit players.

Traditional football recruitment suffers from a bifurcated workflow: scouts either drown in rigid, manual spreadsheet exports across disparate websites, or rely on static one-size-fits-all leaderboards (e.g., top goalscorers) that fail to account for position-specific tactical requirements, club budget constraints, or age profiles.

**AI Scout bridges this chasm by harmonising four distinct engineering disciplines:**
1. **Natural Language Understanding (LLM)**: Translates conversational recruitment queries into mathematically valid query filters and metric weights.
2. **Deterministic Multi-Criteria Scoring**: Normalises incomparable statistical dimensions into a unified, position-aware scoring index with complete score contribution transparency.
3. **Machine Learning Market Inefficiency Detection**: Supervised regression models identify players whose underlying on-pitch performance exceeds their current financial valuation.
4. **Vectorised Similarity Matching**: High-dimensional Cosine Similarity identifies tactical doppelgängers and replacement candidates across global leagues.

---

## 2. The Core Problem

### 2.1 The Industry Bottleneck
Recruitment needs in professional football are deeply heterogeneous:
- A club with a €15M transfer budget needs young, high-upside players with low wages.
- A club replacing a veteran playmaker needs immediate passing reliability and ball retention, with zero regard for resale potential.
- A team operating in a low-block defensive system cares about aerial dominance, clearances, and tackling volume, whereas a high-pressing team cares about counter-pressing recoveries and high defensive line pace.

Existing free and entry-level tools cannot answer these questions dynamically. Analysts must manually export data from Wyscout, Transfermarkt, or Understat, clean messy CSV tables in Microsoft Excel, hand-code normalization formulas, and manually adjust for differing player minutes. This workflow is slow, error-prone, unrepeatable, and inaccessible to non-technical directors.

### 2.2 Incomparability of Football Numbers
Football statistics exist in wildly differing units and scales:
- Age is measured in integer years ($17 - 38$).
- Transfer value is measured in millions of euros ($€0.1M - €180M$).
- Pass completion is measured in percentage points ($50\% - 96\%$).
- Goals and assists are measured in per-90 rates ($0.00 - 1.25$).

Directly summing or comparing these numbers without scientific normalisation produces mathematically meaningless rankings where financial valuations or minute totals completely drown out tactical performance indicators.

---

## 3. Formal Problem Statement
> **Formal Problem Statement**:
> To design, develop, and deploy an AI-powered football scouting intelligence platform that:
> 1. Ingests and standardizes multi-league player demographic, performance, and valuation datasets;
> 2. Accepts recruitment requirements in unrestricted natural language and safely converts them into validated, allowlisted statistical criteria;
> 3. Executes deterministic, position-aware normalisation and weighted multi-criteria ranking across eligible players;
> 4. Applies supervised machine learning regression to detect market valuation inefficiencies and unsupervised vector cosine similarity to identify tactical comparables;
> 5. Produces mathematically auditable score breakdowns and evidence-grounded scouting reports to augment human decision-making.

---

## 4. Key Objectives & Success Criteria

| Target Objective | Verification Metric | Outcome in AI Scout |
| :--- | :--- | :--- |
| **Natural Language Parsing** | Translates natural text to structured JSON schema | Validates against `StatRegistry` allowlist; fallback regex parser for offline execution |
| **Mathematical Precision** | Reproduces worked reference example | Unit tests assert exact decimal results for Formula A and Formula B |
| **Zero Hallucination** | No invented statistics in reports | Reports cite only retrieved database numbers; nulls reported as "data unavailable" |
| **Market Value Modeling** | Regression model outperforming naive median | Random Forest Regressor trained on 16+ features reporting $R^2$, MAE, and RMSE |
| **System Reproducibility** | Single-command deployment | Dockerfile & Docker-Compose running full API and UI from one command |
