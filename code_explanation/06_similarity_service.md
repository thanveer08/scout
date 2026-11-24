# Architectural Deep-Dive: Cosine Similarity & Tactical Archetype Matching

## 1. Module Overview
- **Source File**: `backend/app/services/similarity_service.py`
- **Component Purpose**: Unsupervised vector similarity engine that finds statistical doppelgängers and replacement candidates for any selected target player using position-aware cosine metrics.

---

## 2. What The Code Is
- **`SimilarityService` Class**:
  - Dynamically extracts position-tailored feature subsets (e.g. Forwards are compared on $xG$, shot accuracy, and carries; Midfielders on progressive passing, tackles, and ball retention).
  - Normalises feature vectors to unit length $\|\vec{v}\|_2 = 1.0$.
  - Computes the Cosine Similarity metric:
    $$\cos(\theta) = \frac{\vec{u} \cdot \vec{v}}{\|\vec{u}\|_2 \|\vec{v}\|_2}$$
  - Generates side-by-side metric comparison tables between target and candidates.

---

## 3. Why The Code Works
```python
def _build_vector(self, player: dict, features: list[str]) -> Optional[np.ndarray]:
    values = [float(player.get(feat, 0) or 0) for feat in features]
    vector = np.array(values, dtype=np.float64)
    norm = np.linalg.norm(vector)
    if norm == 0:
        return None
    return vector / norm  # Normalize to unit sphere
```
- **Why Position-Aware Feature Subsets?**:
  ```python
  SIMILARITY_FEATURES_BY_POSITION = {
      "forward": ["goals_per_90", "assists_per_90", "xg_per_90", "shots_on_target_pct", ...],
      "midfielder": ["progressive_passes_per_90", "tackles_per_90", "passes_completed_pct", ...]
  }
  ```
  If you compare two central midfielders using a feature vector that includes raw goals and clearances, their similarity score will be heavily polluted by irrelevant noise. By tailoring feature dimensions to each position group, similarity measures the true *tactical style* of the player.
- **Why Cosine Similarity instead of Euclidean Distance?**:
  In high-dimensional sports analytics, Euclidean distance $\|\vec{u} - \vec{v}\|$ measures the *magnitude of volume*, whereas Cosine Similarity measures the *angle of stylistic proportion*. 
  For example, consider Player A (experienced starter playing 3,000 mins) and Player B (promising youngster playing 1,000 mins). If both allocate 60% of their offensive actions to progressive passing and 40% to defensive ball recovery, their style is identical. Euclidean distance would reject them because of raw volume differences; Cosine Similarity recognizes them as tactical twins.

---

## 4. Why Not The Other Code? (Alternative Architecture Analysis)

| Alternative Approach | Why We Did Not Choose It | Technical Limitation / Risk |
| :--- | :--- | :--- |
| **Euclidean Distance ($L_2$ Norm)** | $\|\vec{a} - \vec{b}\|$ distance in Euclidean space | Flawed for player comparison. Heavily biased by playing time and physical scale. A player worth €100M with huge minute volumes is far from everyone regardless of tactical similarity. |
| **Deep Learning Autoencoders / Embeddings** | Latent embeddings from neural networks | Black-box representations. A scout cannot see *why* two players are similar. Cosine similarity on explicit football metrics allows transparent side-by-side metric inspection. |
| **Comparing Across All Positions Indiscriminately** | Calculating similarity between strikers and centre-backs | Nonsensical results. A striker with high defensive workrate might match a full-back, which provides zero actionable insight to a recruitment department. |

---

## 5. Why We Thought Of It
In the real world of professional recruitment (e.g. Brighton replacing Moisés Caicedo or Liverpool replacing Sadio Mané), clubs do not look for the "best player in the world"; they look for a player who replicates the specific tactical profile, ball progression habits, and defensive duties of the departing star at a fraction of the cost.

---

## 6. Questions The Judge Can Ask & Winning Answers

### Q1: "Why do you use Cosine Similarity instead of Euclidean distance to find similar players?"
> **Winning Answer**: 
> "Euclidean distance is sensitive to magnitude and scale. If one player plays for a dominant possession team (800 passes per season) and another plays for a counter-attacking side (350 passes), Euclidean distance marks them as distant. Cosine similarity measures the orientation of the vector in multi-dimensional space, capturing tactical shape, playing style, and role proportions independently of raw team possession volume."

### Q2: "Can your similarity engine distinguish between an attacking playmaker and a defensive midfielder?"
> **Winning Answer**: 
> "Yes. Our midfielder feature vector includes both offensive progression metrics (`progressive_passes_per_90`, `key_passes_per_90`) and defensive metrics (`tackles_per_90`, `interceptions_per_90`). A ball-winning anchor's vector points strongly towards defensive dimensions, while a playmaker points towards creative dimensions, resulting in low cosine similarity between them."

### Q3: "What prevents a player from being returned as their own most similar match?"
> **Winning Answer**: 
> "The engine explicitly checks `player['player_id'] == target_player['player_id']` and filters out the target record from the candidate matrix before sorting and returning the top $K$ neighbours."
