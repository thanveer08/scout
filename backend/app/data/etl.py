"""
ETL Pipeline — Extract, Transform, Load player data into the database.

Handles:
  1. Generating mock data (or loading from CSV if real data is available)
  2. Cleaning and validating records
  3. Computing derived fields (age, per-90 stats)
  4. Loading into the SQLAlchemy database

WHY a separate ETL module?
  - Keeps data preparation logic out of the API routes.
  - Can be run independently (CLI script) before starting the server.
  - Same pipeline works for mock data and real CSV imports.
  - Validation catches bad data before it corrupts rankings.
"""

from datetime import date, datetime
from sqlalchemy.orm import Session
from app.database import SessionLocal, init_db
from app.models.player import Player, Club, PlayerSeasonStats, PlayerValuation
from app.data.generate_mock_data import generate_all_data


def clean_and_validate(data: dict) -> dict:
    """
    Apply data quality checks and cleaning rules.

    Checks:
      - No duplicate player IDs
      - Ages within realistic range (15-45)
      - No negative minutes
      - No market values below 0
      - Position groups are valid
    """
    valid_positions = {"goalkeeper", "defender", "midfielder", "forward"}
    cleaned_players = []
    seen_ids = set()

    for p in data["players"]:
        pid = p["player_id"]
        if pid in seen_ids:
            print(f"WARNING: Duplicate player_id {pid} — skipping")
            continue
        seen_ids.add(pid)

        age = p.get("age", 0)
        if not (15 <= age <= 45):
            print(f"WARNING: Player {p['name']} has unrealistic age {age} — clamping")
            p["age"] = max(15, min(45, age))

        if p.get("position_group") not in valid_positions:
            print(f"WARNING: Player {p['name']} has invalid position_group: {p.get('position_group')}")
            continue

        cleaned_players.append(p)

    # Validate stats
    cleaned_stats = []
    for s in data["season_stats"]:
        if s.get("minutes_played", 0) < 0:
            s["minutes_played"] = 0
        cleaned_stats.append(s)

    # Validate valuations
    cleaned_valuations = []
    for v in data["valuations"]:
        if v.get("market_value_eur", 0) < 0:
            v["market_value_eur"] = 0
        cleaned_valuations.append(v)

    return {
        "clubs": data["clubs"],
        "players": cleaned_players,
        "season_stats": cleaned_stats,
        "valuations": cleaned_valuations,
    }


def load_to_database(data: dict, db: Session):
    """Load cleaned data into the database."""

    # --- Clubs ---
    for club_data in data["clubs"]:
        club = Club(
            club_id=club_data["club_id"],
            name=club_data["name"],
            league=club_data["league"],
            country=club_data["country"],
        )
        db.merge(club)  # merge = insert or update

    db.flush()

    # --- Players ---
    for player_data in data["players"]:
        dob = None
        if player_data.get("date_of_birth"):
            if isinstance(player_data["date_of_birth"], str):
                dob = date.fromisoformat(player_data["date_of_birth"])
            else:
                dob = player_data["date_of_birth"]

        player = Player(
            player_id=player_data["player_id"],
            name=player_data["name"],
            date_of_birth=dob,
            age=player_data.get("age"),
            nationality=player_data.get("nationality"),
            position=player_data.get("position"),
            position_group=player_data.get("position_group"),
            height_cm=player_data.get("height_cm"),
            foot=player_data.get("foot"),
            current_club_id=player_data.get("current_club_id"),
            current_club_name=player_data.get("current_club_name"),
            image_url=player_data.get("image_url"),
        )
        db.merge(player)

    db.flush()

    # --- Season Stats ---
    for stat_data in data["season_stats"]:
        stat = PlayerSeasonStats(
            player_id=stat_data["player_id"],
            season=stat_data.get("season", "2025-2026"),
            competition=stat_data.get("competition"),
            minutes_played=stat_data.get("minutes_played", 0),
            appearances=stat_data.get("appearances", 0),
            goals=stat_data.get("goals", 0),
            assists=stat_data.get("assists", 0),
            goals_per_90=stat_data.get("goals_per_90", 0),
            assists_per_90=stat_data.get("assists_per_90", 0),
            xg=stat_data.get("xg"),
            xa=stat_data.get("xa"),
            xg_per_90=stat_data.get("xg_per_90"),
            xa_per_90=stat_data.get("xa_per_90"),
            passes_completed=stat_data.get("passes_completed", 0),
            passes_attempted=stat_data.get("passes_attempted", 0),
            passes_completed_pct=stat_data.get("passes_completed_pct"),
            key_passes=stat_data.get("key_passes", 0),
            key_passes_per_90=stat_data.get("key_passes_per_90", 0),
            progressive_passes=stat_data.get("progressive_passes", 0),
            progressive_passes_per_90=stat_data.get("progressive_passes_per_90", 0),
            through_balls=stat_data.get("through_balls", 0),
            long_balls_completed_pct=stat_data.get("long_balls_completed_pct"),
            crosses=stat_data.get("crosses", 0),
            crosses_per_90=stat_data.get("crosses_per_90", 0),
            progressive_carries=stat_data.get("progressive_carries", 0),
            progressive_carries_per_90=stat_data.get("progressive_carries_per_90", 0),
            dribbles_completed=stat_data.get("dribbles_completed", 0),
            dribbles_completed_pct=stat_data.get("dribbles_completed_pct"),
            tackles=stat_data.get("tackles", 0),
            tackles_per_90=stat_data.get("tackles_per_90", 0),
            interceptions=stat_data.get("interceptions", 0),
            interceptions_per_90=stat_data.get("interceptions_per_90", 0),
            blocks=stat_data.get("blocks", 0),
            clearances=stat_data.get("clearances", 0),
            aerial_duels_won=stat_data.get("aerial_duels_won", 0),
            aerial_duels_won_pct=stat_data.get("aerial_duels_won_pct"),
            shots=stat_data.get("shots", 0),
            shots_on_target=stat_data.get("shots_on_target", 0),
            shots_on_target_pct=stat_data.get("shots_on_target_pct"),
            yellow_cards=stat_data.get("yellow_cards", 0),
            red_cards=stat_data.get("red_cards", 0),
            fouls_committed=stat_data.get("fouls_committed", 0),
            fouls_drawn=stat_data.get("fouls_drawn", 0),
        )
        db.add(stat)

    db.flush()

    # --- Valuations ---
    for val_data in data["valuations"]:
        val_date = val_data.get("date", "2026-09-01")
        if isinstance(val_date, str):
            val_date = date.fromisoformat(val_date)

        valuation = PlayerValuation(
            player_id=val_data["player_id"],
            date=val_date,
            market_value_eur=val_data["market_value_eur"],
        )
        db.add(valuation)

    db.commit()


def run_etl(num_players: int = 3000):
    """
    Full ETL Pipeline:
      1. Preferentially extract authentic top real-world players from FIFA 23 dataset
      2. Clean, validate, and compute per-90 metrics
      3. Create database tables
      4. Load into SQLite database
      5. Retrain ML Valuation Model
    """
    import os
    csv_path = os.path.join(os.path.dirname(__file__), "players_fifa23.csv")
    
    if os.path.exists(csv_path):
        print("=" * 60)
        print(f"AI Scout Real-World Player ETL Pipeline (Top {num_players} Stars)")
        print("=" * 60)
        from app.data.ingest_real_players import ingest_top_real_players, retrain_ml_model
        ingest_top_real_players(limit=num_players)
        retrain_ml_model()
        print("\n" + "=" * 60)
        print("Real-Player ETL & ML Training Complete!")
        print("=" * 60)
        return

    print("=" * 60)
    print("AI Scout ETL Pipeline (Mock Data Fallback)")
    print("=" * 60)

    # Step 1: Generate
    print("\n[1/4] Generating mock data...")
    raw_data = generate_all_data(num_players=num_players)
    print(f"  Generated: {len(raw_data['players'])} players, "
          f"{len(raw_data['clubs'])} clubs, "
          f"{len(raw_data['season_stats'])} stat records, "
          f"{len(raw_data['valuations'])} valuations")

    # Step 2: Clean
    print("\n[2/4] Cleaning and validating...")
    clean_data = clean_and_validate(raw_data)
    print(f"  After cleaning: {len(clean_data['players'])} players")

    # Step 3: Create tables
    print("\n[3/4] Creating database tables...")
    init_db()
    print("  Tables created.")

    # Step 4: Load
    print("\n[4/4] Loading into database...")
    db = SessionLocal()
    try:
        load_to_database(clean_data, db)
        print("  Data loaded successfully!")
    except Exception as e:
        db.rollback()
        print(f"  ERROR: {e}")
        raise
    finally:
        db.close()

    print("\n" + "=" * 60)
    print("ETL Complete!")
    print("=" * 60)


if __name__ == "__main__":
    run_etl()
