# Data Dictionary & Complete Metrics Reference

This document serves as the official data reference for the **AI Scout** platform, detailing all 24+ tracked performance and biometric variables, their units, calculation methods, directional polarity, and positional applicability.

---

## 1. Demographics & Identity (Table: `players`)

| Column Name | Data Type | Unit | Nullable? | Description |
| :--- | :--- | :--- | :---: | :--- |
| `player_id` | Integer | ID | No | Unique official FIFA player ID primary key |
| `name` | String(200) | Text | No | Recognized player name (e.g. "Lamine Yamal", "Cole Palmer", "Pedri", "Kylian Mbappé") |
| `date_of_birth` | Date | YYYY-MM-DD | Yes | Player date of birth |
| `age` | Integer | Years | Yes | Age of player in current 2026 season (15 - 45) |
| `nationality` | String(100) | Text | Yes | Sporting nationality |
| `position` | String(50) | Text | Yes | Granular tactical position (e.g. "Central Midfielder", "Right Winger", "Centre-Back") |
| `position_group` | String(30) | Enum | Yes | Macro tactical group: `goalkeeper`, `defender`, `midfielder`, `forward` |
| `height_cm` | Integer | cm | Yes | Physical player height in centimetres (165 - 205) |
| `foot` | String(10) | Enum | Yes | Preferred playing foot: `Left`, `Right`, `Both` |
| `current_club_id` | Integer | FK | Yes | Foreign key reference to `clubs.club_id` |
| `current_club_name`| String(200)| Text | Yes | Real 2026 club name (e.g. Real Madrid CF, FC Barcelona, Chelsea, Arsenal, Manchester City) |
| `image_url` | String(500)| URL | Yes | High-resolution face photo URL from Sofifa/FIFA CDN |

---

## 2. Valuation Matrix (Table: `player_valuations`)

| Column Name | Data Type | Unit | Polarity | Description |
| :--- | :--- | :--- | :---: | :--- |
| `market_value_eur`| Float | EUR (€) | Lower | Current estimated transfer market valuation in Euros (€). Lower is better for recruitment budget optimization. |
| `date` | Date | YYYY-MM-DD | — | Effective valuation snapshot date |

---

## 3. Performance Metrics (Table: `player_season_stats`)

### 3.1 Playing Time & Experience
| Stat Token | Column Name | Unit | Polarity | Positions | Description |
| :--- | :--- | :--- | :---: | :--- | :--- |
| `minutes` | `minutes_played` | Minutes | Higher | All | Total senior match minutes played in the season |
| `appearances` | `appearances` | Matches | Higher | All | Total appearances (starts + substitutions) |

### 3.2 Goal Threat & Finishing
| Stat Token | Column Name | Unit | Polarity | Positions | Description |
| :--- | :--- | :--- | :---: | :--- | :--- |
| `goals` | `goals` | Goals | Higher | Outfield | Total non-penalty goals scored in the season |
| `goals_per_90` | `goals_per_90` | per 90 | Higher | Outfield | Goals scored normalized per 90 minutes of active play |
| `xg` | `xg` | Goals | Higher | Outfield | Cumulative Expected Goals based on shot location & angle |
| `xg_per_90` | `xg_per_90` | per 90 | Higher | Outfield | Expected goals per 90 minutes played |
| `shot_accuracy`| `shots_on_target_pct` | % | Higher | Outfield | Percentage of shots on target divided by total shots |

### 3.3 Passing & Playmaking
| Stat Token | Column Name | Unit | Polarity | Positions | Description |
| :--- | :--- | :--- | :---: | :--- | :--- |
| `passing` | `passes_completed_pct` | % | Higher | All | Percentage of attempted passes successfully completed |
| `progressive_passing` | `progressive_passes_per_90`| per 90 | Higher | All | Completed passes moving the ball $\ge 10\text{m}$ closer to opponent goal |
| `key_passes` | `key_passes_per_90` | per 90 | Higher | Outfield | Passes leading directly to a teammate shot attempt per 90 |
| `xa` | `xa` | Assists | Higher | Outfield | Cumulative Expected Assists based on pass delivery quality |
| `xa_per_90` | `xa_per_90` | per 90 | Higher | Outfield | Expected assists per 90 minutes played |
| `through_balls`| `through_balls` | Passes | Higher | Mid / Fwd | Completed passes sent through defensive lines into open space |
| `crosses` | `crosses_per_90` | per 90 | Higher | Def / Mid / Fwd | Successful deliveries into the penalty box from wide zones per 90 |

### 3.4 Ball Progression & Dribbling
| Stat Token | Column Name | Unit | Polarity | Positions | Description |
| :--- | :--- | :--- | :---: | :--- | :--- |
| `progressive_carries`| `progressive_carries_per_90`| per 90 | Higher | Outfield | Continuous ball carries advancing $\ge 10\text{m}$ toward goal |
| `dribbles` | `dribbles_completed` | Dribbles | Higher | Outfield | Successful take-ons past an active defending opponent |
| `dribble_success` | `dribbles_completed_pct` | % | Higher | Outfield | Percentage of attempted take-ons completed |

### 3.5 Defensive Workrate & Duels
| Stat Token | Column Name | Unit | Polarity | Positions | Description |
| :--- | :--- | :--- | :---: | :--- | :--- |
| `tackles` | `tackles_per_90` | per 90 | Higher | All | Successful challenges dispossessing an opponent per 90 |
| `interceptions` | `interceptions_per_90` | per 90 | Higher | All | Intercepted passes reading opposition passing lanes per 90 |
| `aerial` | `aerial_duels_won_pct` | % | Higher | Def / Mid / Fwd | Percentage of contested aerial duels won |
| `discipline` | `yellow_cards` | Cards | Lower | All | Disciplinary caution count (lower is cleaner/better) |
