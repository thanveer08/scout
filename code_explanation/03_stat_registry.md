# Architectural Deep-Dive: Stat Registry & Allowlist Architecture

## 1. Module Overview
- **Source File**: `backend/app/services/stat_registry.py`
- **Component Purpose**: The single source of truth and security boundary for all measurable football attributes. Enforces column allowlisting, directional orientation, and positional applicability.

---

## 2. What The Code Is
- **`StatDefinition` Data Class**: An immutable value object encapsulating:
  - `name`: User-facing canonical metric token (e.g., `"passing"`, `"goals_per_90"`, `"age"`).
  - `column`: Actual physical column in the underlying database table.
  - `direction`: Mathematical polarity—`"higher"` (higher value is better) vs `"lower"` (lower value is better, such as age, market value, or cards).
  - `positions`: Allowed positional categories (`goalkeeper`, `defender`, `midfielder`, `forward`).
  - `is_per_90`: Metadata indicator distinguishing volume from per-minute intensity.
- **`StatRegistry` Class**: A registry pattern implementing:
  - Security allowlist enforcement.
  - Position validation checking.
  - Schema exposure for the UI via `/stats`.

---

## 3. Why The Code Works
```python
@dataclass(frozen=True)
class StatDefinition:
    name: str
    column: str
    direction: str
    positions: list[str]
    display_name: str
    description: str
    unit: str = ""
    is_per_90: bool = False
    source_table: str = "player_season_stats"
```
- **Allowlist Defense-in-Depth**: Dynamic query building in database applications is notoriously dangerous if user-supplied keys are placed directly into queries. In our architecture, the scoring engine queries the registry:
  ```python
  if not self.registry.validate_stat_name(stat_name):
      raise ValueError(f"Unknown stat '{stat_name}'")
  ```
  Only known, pre-vetted database columns are ever queried. If an attacker submits SQL payloads like `"passing; DROP TABLE players;"`, it is immediately rejected as an invalid stat token.
- **Directional Polarity Alignment**:
  ```python
  StatDefinition(name="age", column="age", direction="lower", ...)
  StatDefinition(name="value", column="market_value_eur", direction="lower", ...)
  ```
  A budget scout searching for bargains values a €5M player over a €50M player. An academy scout values a 19-year-old over a 32-year-old. The registry encodes this domain rule directly into the metric metadata, allowing the scoring engine to systematically invert the normalised scale (`100.0 - normalised_val`).

---

## 4. Why Not The Other Code? (Alternative Architecture Analysis)

| Alternative Approach | Why We Did Not Choose It | Technical Limitation / Risk |
| :--- | :--- | :--- |
| **Hardcoded `if/elif` statements in routes** | Giant conditional blocks checking stats in controllers | High coupling. Adding a new stat (e.g. `pressures_per_90`) requires editing multiple endpoints, schemas, and engines. |
| **Dynamic SQL queries directly from JSON keys** | `SELECT {key} FROM player_season_stats` | Critical SQL injection vulnerability. Never allow HTTP inputs to dictate database column names without an allowlist. |
| **Database-stored metric dictionary** | Storing metric metadata in a database table | Unnecessary network I/O overhead. Metric definitions are application business rules and should be compiled into memory as static immutable code. |

---

## 5. Why We Thought Of It
Football statistics are inherently heterogeneous and context-sensitive:
- A goalkeeper completing 75% of long balls is world-class.
- A central midfielder completing 75% of short passes is a liability.
- Goals scored are meaningless when evaluating a full-back's ball progression.
By establishing an explicit `StatRegistry` with `applicable_positions`, the platform prevents scouts from running statistically absurd queries (such as judging goalkeepers on expected goals).

---

## 6. Questions The Judge Can Ask & Winning Answers

### Q1: "How does the Stat Registry prevent SQL injection in dynamic sorting?"
> **Winning Answer**: 
> "The Stat Registry functions as a strict cryptographic allowlist. User queries never interact with SQL column identifiers directly. The backend validates every incoming stat token against the in-memory registry hash map in `O(1)` time. If the token is not present in the pre-defined whitelist, the request is aborted immediately before any SQL AST or query execution is generated."

### Q2: "Can your system handle stats where lower is better, like yellow cards or player age?"
> **Winning Answer**: 
> "Yes, every metric in the registry specifies a `direction` property (`'higher'` or `'lower'`). For `'lower'` metrics, the scoring engine automatically flips the normalised score (`100 - x`). A 19-year-old receives a 100/100 age suitability score, while a 34-year-old receives a 0/100, allowing seamless linear combination in multi-criteria objective functions."

### Q3: "How difficult is it to add a new advanced metric like Expected Threat (xT)?"
> **Winning Answer**: 
> "It requires exactly one line of configuration in the `StatRegistry._register_defaults()` method specifying its column name, position groups, and direction. The rest of the platform—including the FastAPI schema, the `/stats` endpoint, the frontend slider generator, and the scoring engine—instantly discovers and incorporates the new metric without any code rewrites."
