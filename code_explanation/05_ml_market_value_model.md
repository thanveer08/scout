# Architectural Deep-Dive: Machine Learning Market Value & Inefficiency Detector

## 1. Module Overview
- **Source File**: `backend/app/services/ml_service.py`
- **Component Purpose**: Supervised tabular regression pipeline that learns historical market valuation mechanics, predicts fair market value from 16+ multidimensional performance features, and discovers market inefficiencies ("undervalued" recruitment targets).

---

## 2. What The Code Is
- **`MarketValueModel` Class**:
  - Encapsulates feature transformation, label encoding, scaling, training, inference, and serialization.
  - Architecture: **Random Forest Regressor** (`n_estimators=200`, `max_depth=15`, `min_samples_split=5`).
  - Feature Matrix:
    - Demographic: `age`, `minutes_played`
    - Scoring & Creation: `goals_per_90`, `assists_per_90`, `xg_per_90`, `xa_per_90`, `key_passes_per_90`
    - Ball Progression: `passes_completed_pct`, `progressive_passes_per_90`, `progressive_carries_per_90`, `dribbles_completed`
    - Defensive Workrate: `tackles_per_90`, `interceptions_per_90`, `aerial_duels_won_pct`
    - Categorical: `position_group`, `league`
  - Target Transformation: Logarithmic scaling $\log(1 + y)$ to normalize heavily right-skewed football transfer valuations.

---

## 3. Why The Code Works
```python
# Target Log-Transformation
y_log = np.log1p(y)

# Feature Scaling
self.scaler = StandardScaler()
X_train_scaled = self.scaler.fit_transform(X_train)
X_test_scaled = self.scaler.transform(X_test)

# Random Forest Training
self.model = RandomForestRegressor(
    n_estimators=200,
    max_depth=15,
    min_samples_split=5,
    min_samples_leaf=2,
    random_state=42,
    n_jobs=-1,
)
self.model.fit(X_train_scaled, y_train)

# Inverse Transformation back to EUR
y_pred = np.expm1(y_pred_log)
```
- **Why Log-Transform the Target?**: Player valuations do not follow a Gaussian normal distribution; they are exponentially skewed. A few global superstars are valued at €150M+, while hundreds of solid top-flight professionals are valued between €2M and €15M. Without $\log(1 + y)$ transformation, the MSE loss function is overwhelmed by superstar outliers and produces erratic predictions across the middle 80% of the player population.
- **Value Gap Formula (The Screening Signal)**:
  $$\text{Value Gap} = \hat{y}_{\text{predicted}} - y_{\text{actual}}$$
  $$\text{Gap Percentage} = \frac{\hat{y}_{\text{predicted}} - y_{\text{actual}}}{y_{\text{actual}}} \times 100\%$$
  When $\text{Value Gap} > 0$, the player's underlying statistical output resembles that of players typically commanding a higher transfer fee in the market.

---

## 4. Why Not The Other Code? (Alternative Architecture Analysis)

| Alternative Approach | Why We Did Not Choose It | Technical Limitation / Risk |
| :--- | :--- | :--- |
| **Deep Neural Network (MLP / PyTorch)** | 4-layer fully connected deep neural net | Severe overfitting on small-to-medium tabular datasets (~2,000 to 10,000 players). Deep learning requires massive hyperparameter tuning and lacks native feature importance interpretability. |
| **Linear / Ridge Regression** | Ordinary Least Squares regression | Incapable of modeling non-linear interactions. A 34-year-old winger with 10 goals is valued completely differently than a 21-year-old winger with 10 goals. Tree ensembles capture these non-linear interaction splits naturally. |
| **Training without Train/Test Splits** | Evaluating on the training data | High risk of data leakage and deceptive $R^2 = 0.99$ metrics that fail completely when applied to unseen players or new seasons. |
| **Claiming the model predicts "True Talent"** | Presenting predictions as absolute truth | Methodologically flawed. Market value is a social and commercial construct influenced by contracts, agent hype, and club wealth, not a direct measurement of biological football talent. |

---

## 5. Why We Thought Of It
In recruitment economics (the "Moneyball" thesis), football clubs cannot compete with sovereign wealth funds on raw financial expenditure. Instead, mid-tier and developing clubs must exploit systematic pricing inefficiencies: finding players whose underlying performance metrics warrant a €20M valuation but who are currently priced at €8M due to playing in a less commercialised league or having lower media exposure.

---

## 6. Questions The Judge Can Ask & Winning Answers

### Q1: "Does a high predicted value mean the player is guaranteed to succeed?"
> **Winning Answer**: 
> "Absolutely not. We explicitly position this model as an *anomaly screening signal*, not a talent oracle. A positive value gap indicates that the player's statistical output resembles players who trade at higher valuations. It cannot evaluate dressing room culture, tactical coaching adaptability, tactical discipline, or medical injury resilience. Human scouts must review video and conduct background investigations before any capital is committed."

### Q2: "How did you prevent data leakage during model training?"
> **Winning Answer**: 
> "First, the feature set is strictly restricted to season metrics and demographic attributes observable on or before the valuation snapshot date; no future match outcomes or subsequent transfer fee figures are included. Second, we apply standard train/test separation (80/20) and fit our `StandardScaler` strictly on the training partition before transforming the test partition."

### Q3: "What evaluation metrics do you report for this model?"
> **Winning Answer**: 
> "We compute and report three complementary evaluation metrics on held-out test data:
> 1. **$R^2$ Score**: Measures variance explained by the model relative to a naive baseline.
> 2. **Mean Absolute Error (MAE)**: Measures average absolute prediction error in euros (€).
> 3. **Root Mean Squared Error (RMSE)**: Penalises large outlier mispredictions."
