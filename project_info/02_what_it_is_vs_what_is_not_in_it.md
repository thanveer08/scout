# Scope Boundaries: What AI Scout Is vs. What It Is NOT

In high-stakes sports analytics and software engineering competitions, defining what a platform **does not do** is just as critical as defining what it does. This document establishes the unambiguous scope boundary of **AI Scout**.

---

## 1. What AI Scout IS

### 1.1 An AI-Assisted Decision Support System
- AI Scout is a decision augmentation platform designed to filter out 98% of statistical noise so human chief scouts can focus their limited video and in-person scouting time on the top 2% of mathematically verified candidates.

### 1.2 A Transparent, Explainable Multi-Criteria Engine
- It is a deterministic calculator. If Rahul scores 60.0, the platform reveals exactly that 0.0 points came from passing, 30.0 from age, and 30.0 from value. There are zero unexplainable composite black-box numbers.

### 1.3 A Natural-to-Structured Query Compiler
- It is a natural language translation layer that converts human coaching intentions into validated JSON filters without ever allowing untrusted natural language to touch raw database queries.

### 1.4 A Statistical Screening Signal Detector
- It uses machine learning to detect when a player's statistical output resembles players who trade at higher valuations, flagging them as potential value investments.

---

## 2. What AI Scout IS NOT

### 2.1 NOT an Automated Talent Oracle
- **What this means**: AI Scout **never** guarantees that a player will succeed at a new club. A player with elite progressive passing numbers may fail because of dressing room personality conflicts, language barriers, tactical incompatibility with the manager's philosophy, homesickness, or chronic cartilage injuries.
- **Why excluded**: Pure numerical data cannot measure human psychology, locker-room dynamics, or biological injury vulnerability.

### 2.2 NOT a Direct Financial Valuation Appraisal
- **What this means**: The predicted value from our Machine Learning model is a statistical benchmark, not an appraisal of what a club *must* pay. A player's real transfer fee is dictated by contract expiration dates, release clauses, agent commissions, and auction competition between rival clubs.
- **Why excluded**: Contractual legalities and private negotiation dynamics are not public data points.

### 2.3 NOT a Live Real-Time Match Data Tracker
- **What this means**: The system does not stream live minute-by-minute ball events or real-time GPS coordinates during a live Saturday afternoon match.
- **Why excluded**: Live telemetric streaming requires enterprise sub-second streaming infrastructure (Apache Kafka / WebSockets) and multi-million-dollar optical camera installations (Hawk-Eye / Second Spectrum) outside the scope of an offline scouting engine.

### 2.4 NOT a Unrestricted Free-Form Text Generator
- **What this means**: The LLM is never allowed to invent player ratings, create synthetic player histories, or execute arbitrary SQL.
- **Why excluded**: LLM hallucinations in sports analytics destroy trust. By confining the LLM to formatting retrieved numbers, hallucination risk is mathematically eliminated.

---

## 3. Scope Comparison Matrix

| Feature / Capability | IN SCOPE (Implemented) | OUT OF SCOPE (Rationale) |
| :--- | :---: | :---: |
| **Natural Language Recruitment Search** | ✅ Yes | — |
| **Deterministic Weighted Ranking** | ✅ Yes | — |
| **Score Contribution Breakdown** | ✅ Yes | — |
| **Dual Normalisation (Min-Max & Percentile)** | ✅ Yes | — |
| **Position-Aware Metric Filtering** | ✅ Yes | — |
| **ML Market Value Regression Model** | ✅ Yes | — |
| **Cosine Vector Similarity Search** | ✅ Yes | — |
| **Evidence-Grounded AI Report Synthesis** | ✅ Yes | — |
| **User Accounts, Profiles & Shortlists** | ✅ Yes | — |
| **Interactive Web Dashboard & Radar Charts** | ✅ Yes | — |
| **Live In-Match GPS Optical Tracking** | ❌ No | Requires enterprise camera installations |
| **Psychological / Culture Fit Assessment** | ❌ No | Subjective human domain; cannot be modeled with tabular stats |
| **Medical / Cartilage Injury Predictor** | ❌ No | Protected HIPAA / GDPR private health records |
| **Contract Clause & Agent Negotiation Bot** | ❌ No | Private legal data; not captured in open datasets |
| **Women's Football / Lower Amateur Leagues** | ❌ No | Limited open-access data consistency |
