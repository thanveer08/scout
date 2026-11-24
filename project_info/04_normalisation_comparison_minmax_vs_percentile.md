# Mathematical Comparison: Min-Max vs. Percentile Normalisation

## 1. The Normalisation Challenge in Football Analytics
Football recruitment queries require combining disparate dimensions into a unified objective ranking score. A scout might seek:
- $40\%$ Pass Completion Percentage ($65\% - 95\%$)
- $30\%$ Player Age ($18 - 35 \text{ years}$)
- $30\%$ Market Value ($€1\text{M} - €100\text{M}$)

Because these values have completely different units and scales, they must be transformed into a dimensionless interval $[0, 100]$.

AI Scout implements two distinct normalisation methods:
1. **Min-Max Feature Scaling**
2. **Percentile-Rank Scaling**

---

## 2. Mathematical Formulations

### 2.1 Min-Max Normalisation
Min-Max scaling performs a linear affine transformation mapping the minimum observed value in the sample to $0.0$ and the maximum to $100.0$:

$$s_{\text{min-max}}(x) = \frac{x - x_{\min}}{x_{\max} - x_{\min}} \times 100$$

When lower values are preferred (e.g. Age or Market Value), the scale is inverted:
$$s_{\text{min-max, inverted}}(x) = 100.0 - \left( \frac{x - x_{\min}}{x_{\max} - x_{\min}} \times 100 \right)$$

#### Zero-Spread Guard:
If all players have the identical value ($x_{\max} = x_{\min}$), the denominator is zero. The engine awards a neutral median score:
$$\text{If } x_{\max} = x_{\min} \implies s(x) = 50.0$$

---

### 2.2 Percentile-Rank Normalisation
Percentile-rank normalisation evaluates a player based on their cumulative relative rank within the position group:

$$s_{\text{percentile}}(x) = \frac{\text{count}(v < x) + 0.5 \times \text{count}(v = x)}{N} \times 100$$
or on sorted indexed subsets:
$$s_{\text{percentile}}(x_i) = \frac{\text{rank}(x_i) - 1}{N - 1} \times 100$$

Where $N$ is the total count of players in the comparison cohort.

---

## 3. Comparative Trade-Off Analysis

| Architectural Criterion | Min-Max Normalisation | Percentile-Rank Normalisation |
| :--- | :--- | :--- |
| **Outlier Robustness** | ❌ **Extremely Fragile**: One superstar (e.g. Haaland scoring 36 goals) inflates $x_{\max}$, compressing all other players into low scores. | ✅ **Highly Resilient**: Outliers occupy the 100th percentile without distorting the spacing between the remaining 99% of players. |
| **Preservation of Distance** | ✅ **Preserves Absolute Scale**: If Player A has 90% passing and Player B has 89%, while Player C has 60%, Min-Max keeps A and B close and C far away. | ❌ **Loses Scale Magnitude**: Only preserves rank ordering. The gap between 90% and 89% looks identical to the gap between 89% and 60% if no one lies between them. |
| **Interpretability** | Moderate: Score reflects percentage of the distance between minimum and maximum observed values. | High: Score of 85 directly translates to: *"Better than 85% of midfielders in the database"*. |
| **Computational Cost** | $O(N)$ single-pass min/max reduction. | $O(N \log N)$ sorting requirement. |

---

## 4. Worked Scenario: The "Haaland Outlier" Problem

Consider four strikers with the following seasonal goal tallies:
- Striker A: 4 goals
- Striker B: 8 goals
- Striker C: 12 goals
- Striker D (Haaland): 36 goals

### Min-Max Calculation ($x_{\min}=4, x_{\max}=36, \text{spread}=32$):
- Striker A: $\frac{4 - 4}{32} \times 100 = \mathbf{0.0}$
- Striker B: $\frac{8 - 4}{32} \times 100 = \mathbf{12.5}$
- Striker C: $\frac{12 - 4}{32} \times 100 = \mathbf{25.0}$
- Striker D: $\frac{36 - 4}{32} \times 100 = \mathbf{100.0}$

*Result*: Strikers B and C (who scored 8 and 12 goals—solid outputs!) receive tiny scores of 12.5 and 25.0 because Haaland's 36 goals stretched the denominator.

### Percentile Calculation ($N=4$):
- Striker A: $\frac{0}{3} \times 100 = \mathbf{0.0}$ (0th percentile)
- Striker B: $\frac{1}{3} \times 100 = \mathbf{33.3}$ (33rd percentile)
- Striker C: $\frac{2}{3} \times 100 = \mathbf{66.7}$ (67th percentile)
- Striker D: $\frac{3}{3} \times 100 = \mathbf{100.0}$ (100th percentile)

*Result*: Percentile ranking gives Striker C a fair, intuitive score (better than 67% of peers), removing the outlier distortion.

---

## 5. Architectural Recommendation in AI Scout
- Use **Min-Max** when evaluating homogeneous, bounded statistics (e.g. `passes_completed_pct` or `aerial_duels_won_pct` where values naturally stay between 50% and 95%).
- Use **Percentile-Rank** when evaluating unconstrained, heavily skewed volume metrics (e.g. `market_value_eur`, `goals_per_90`, or `key_passes_per_90`).
