# Architectural Deep-Dive: Deterministic Scoring & Normalisation Engine

## 1. Module Overview
- **Source File**: `backend/app/services/scoring_engine.py`
- **Component Purpose**: Pure Python, zero-dependency mathematical scoring core that normalises incomparable metrics, flips directional polarities, computes weighted multi-criteria scores, and produces fine-grained score breakdowns.

---

## 2. What The Code Is
- **`ScoringEngine` Class**:
  - Stateless execution engine operating strictly on primitive Python dictionaries and lists.
  - Contains **zero web framework imports** (no FastAPI, no Flask) and **zero database imports** (no SQLAlchemy, no SQL).
  - Implements dual normalisation strategies:
    - **Min-Max Scaling**: `(x - min) / (max - min) * 100`
    - **Percentile-Rank Scaling**: `(rank_below) / (N - 1) * 100`
  - Generates `PlayerScoreBreakdown` objects tracking exact point contributions from every stat.

---

## 3. Why The Code Works

### Normalisation Mathematics
Football numbers operate on incompatible dimensional scales:
- Age: $18 \text{ to } 38 \text{ years}$
- Market Value: $€100{,}000 \text{ to } €150{,}000{,}000$
- Pass Completion: $50\% \text{ to } 96\%$
- Goals per 90: $0.0 \text{ to } 1.25$

You cannot add 21 years to €8,000,000 and 78% passing. The scoring engine normalises each dimension onto a uniform, dimensionless interval:
$$x_{\text{norm}} \in [0, 100]$$

#### 1. Min-Max Implementation with Zero-Spread Guard:
```python
v_min = min(non_null)
v_max = max(non_null)
spread = v_max - v_min

for v in values:
    if v is None:
        result.append(0.0)
    elif spread == 0:
        result.append(50.0)  # Avoid division by zero when all players have identical values
    else:
        result.append((v - v_min) / spread * 100.0)
```
- **Division-by-Zero Protection**: If every eligible midfielder in a small league has 0 red cards, `spread = 0 - 0 = 0`. Standard division crashes. Our engine assigns the neutral midpoint score of `50.0`.

#### 2. Directional Inversion:
```python
if stat_def.direction == "lower":
    normed = [100.0 - v for v in normed]
```
- Once inverted, a lower raw value yields a higher score, allowing direct linear summation.

#### 3. Weighted Sum & Explainability Decomposition:
```python
total_score = sum(normed_stat_i * weight_i)
```
Every point scored is traceable to a specific metric:
$$\text{Score} = \sum_{i=1}^{K} w_i \cdot s_{i}$$
where $\sum w_i = 1.0$.

---

## 4. Verification with Reference Worked Example

The project document defines a canonical mathematical benchmark:
- **Players**:
  - **Rahul**: Age 21, Passing 78%, Value €8M
  - **Marco**: Age 29, Passing 88%, Value €25M
  - **Diego**: Age 24, Passing 82%, Value €12M

### Normalised Matrix (with Age & Value inverted):
- **Passing** ($[78, 88]$, spread = 10):
  - Rahul: $(78 - 78) / 10 \times 100 = \mathbf{0.0}$
  - Diego: $(82 - 78) / 10 \times 100 = \mathbf{40.0}$
  - Marco: $(88 - 78) / 10 \times 100 = \mathbf{100.0}$
- **Age** ($[21, 29]$, spread = 8, inverted):
  - Rahul: $100 - (21 - 21) / 8 \times 100 = \mathbf{100.0}$
  - Diego: $100 - (24 - 21) / 8 \times 100 = \mathbf{62.5}$
  - Marco: $100 - (29 - 21) / 8 \times 100 = \mathbf{0.0}$
- **Value** ($[8, 25]$, spread = 17, inverted):
  - Rahul: $100 - (8 - 8) / 17 \times 100 = \mathbf{100.0}$
  - Diego: $100 - (12 - 8) / 17 \times 100 = \mathbf{76.5}$
  - Marco: $100 - (25 - 8) / 17 \times 100 = \mathbf{0.0}$

### Evaluated Formulas:
1. **Formula A** ($40\%$ Passing, $30\%$ Age, $30\%$ Value):
   - Rahul: $(0 \times 0.4) + (100 \times 0.3) + (100 \times 0.3) = \mathbf{60.0}$
   - Diego: $(40 \times 0.4) + (62.5 \times 0.3) + (76.5 \times 0.3) = \mathbf{57.7}$
   - Marco: $(100 \times 0.4) + (0 \times 0.3) + (0 \times 0.3) = \mathbf{40.0}$
   - **Ranking**: **Rahul (1st) > Diego (2nd) > Marco (3rd)**

2. **Formula B** ($80\%$ Passing, $10\%$ Age, $10\%$ Value):
   - Marco: $(100 \times 0.8) + (0 \times 0.1) + (0 \times 0.1) = \mathbf{80.0}$
   - Diego: $(40 \times 0.8) + (62.5 \times 0.1) + (76.5 \times 0.1) = \mathbf{45.9}$
   - Rahul: $(0 \times 0.8) + (100 \times 0.1) + (100 \times 0.1) = \mathbf{20.0}$
   - **Ranking**: **Marco (1st) > Diego (2nd) > Rahul (3rd)**

Our test suite in `backend/tests/test_scoring_engine.py` programmatically asserts these exact reference results down to floating point precision.

---

## 5. Why Not The Other Code? (Alternative Architecture Analysis)

| Alternative Approach | Why We Did Not Choose It | Technical Limitation / Risk |
| :--- | :--- | :--- |
| **Scoring inside SQL with `ORDER BY (w1*stat1 + w2*stat2)`** | Offloading scoring to the relational database | Severe limitation. SQL cannot compute dynamic percentile ranks across arbitrary filtered subsets without complex window functions that cannot be ported between SQLite and PostgreSQL. Also makes unit testing dependent on database state. |
| **Z-score standardisation `(x - μ) / σ`** | Gaussian normalisation | In football data, distributions are often heavily skewed (e.g. goals scored follow a Poisson distribution, not normal). Z-scores produce unbounded negative and positive numbers that are unintuitive for scouts and impossible to sum cleanly to 100. |
| **Using an LLM to decide the ranking directly** | Asking an AI: "Who is better: Rahul or Marco?" | Non-deterministic, hallucination-prone, un-testable, and expensive. The LLM changes its mind across runs. Math must be computed by a deterministic engine. |

---

## 6. Questions The Judge Can Ask & Winning Answers

### Q1: "Why keep the scoring engine completely decoupled from FastAPI and SQLAlchemy?"
> **Winning Answer**: 
> "Pure functions with zero external dependencies maximize testability and execution speed. We can run hundreds of mathematical test permutations with pytest in under 50 milliseconds without mocking HTTP requests or maintaining test database connections. It also allows this scoring module to run in batch CLI ETL pipelines or PySpark distributed clusters without modification."

### Q2: "What is the vulnerability of Min-Max normalisation, and how does your Percentile method solve it?"
> **Winning Answer**: 
> "Min-Max scaling is sensitive to extreme outliers. For instance, if Erling Haaland scores 36 goals while the rest of the league scores between 2 and 12, the denominator `(36 - 2 = 34)` compresses the rest of the league into a narrow band between 0 and 29. Percentile-rank normalisation eliminates this compression by scoring players based on the fraction of peers they outperform, making the distribution uniform and outlier-resilient."

### Q3: "What happens if a player has missing data for one of the selected metrics?"
> **Winning Answer**: 
> "The player receives a normalised score of 0 for that metric, but we compute and return a `data_coverage` factor (`non_null_stats / total_requested_stats`). The scout can immediately see that a player with a 65 score achieved it with only 50% data coverage, flagging the record for human verification."
