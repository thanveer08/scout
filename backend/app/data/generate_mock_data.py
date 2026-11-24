"""
Mock Data Generator — creates realistic football player data for development.

Generates ~2000 players across 5 top European leagues with:
  - Realistic names, nationalities, and positions
  - Position-appropriate stat distributions
  - Market values correlated with age and performance
  - Season stats for 2025-2026

WHY mock data?
  - No licensing issues — safe for demos and submissions.
  - Instant availability — no downloads or API keys needed.
  - Controllable — we can verify edge cases and known outputs.
  - Realistic enough to demonstrate the platform's capabilities.

The data mimics the structure of Transfermarkt datasets so the ETL
pipeline and models work identically with real data if available later.
"""

import random
import math
from datetime import date, timedelta
from typing import Optional


# ===== Configuration =====

RANDOM_SEED = 42

LEAGUES = {
    "Premier League": {"country": "England", "clubs": [
        "Manchester City", "Arsenal", "Liverpool", "Manchester United",
        "Chelsea", "Newcastle United", "Tottenham Hotspur", "Aston Villa",
        "Brighton", "West Ham United", "Bournemouth", "Crystal Palace",
        "Wolverhampton", "Fulham", "Brentford", "Nottingham Forest",
        "Everton", "Leicester City", "Ipswich Town", "Southampton"
    ]},
    "La Liga": {"country": "Spain", "clubs": [
        "Real Madrid", "Barcelona", "Atletico Madrid", "Real Sociedad",
        "Athletic Bilbao", "Real Betis", "Villarreal", "Girona",
        "Sevilla", "Valencia", "Osasuna", "Celta Vigo",
        "Getafe", "Mallorca", "Las Palmas", "Rayo Vallecano",
        "Alaves", "Cadiz", "Granada", "Almeria"
    ]},
    "Bundesliga": {"country": "Germany", "clubs": [
        "Bayern Munich", "Borussia Dortmund", "RB Leipzig", "Bayer Leverkusen",
        "Union Berlin", "Eintracht Frankfurt", "VfB Stuttgart", "Freiburg",
        "Wolfsburg", "Hoffenheim", "Werder Bremen", "Mainz 05",
        "Borussia Monchengladbach", "FC Koln", "Augsburg", "Heidenheim",
        "Darmstadt", "Bochum"
    ]},
    "Serie A": {"country": "Italy", "clubs": [
        "Inter Milan", "AC Milan", "Napoli", "Juventus",
        "Atalanta", "Roma", "Lazio", "Fiorentina",
        "Bologna", "Torino", "Monza", "Udinese",
        "Sassuolo", "Empoli", "Lecce", "Cagliari",
        "Genoa", "Verona", "Salernitana", "Frosinone"
    ]},
    "Ligue 1": {"country": "France", "clubs": [
        "Paris Saint-Germain", "Marseille", "Monaco", "Lille",
        "Nice", "Lyon", "Lens", "Rennes",
        "Strasbourg", "Toulouse", "Montpellier", "Nantes",
        "Reims", "Brest", "Le Havre", "Metz",
        "Lorient", "Clermont Foot"
    ]},
}

NATIONALITIES = [
    "English", "Spanish", "German", "French", "Italian",
    "Brazilian", "Argentine", "Portuguese", "Dutch", "Belgian",
    "Colombian", "Nigerian", "Senegalese", "Ghanaian", "Cameroonian",
    "Croatian", "Serbian", "Norwegian", "Danish", "Swedish",
    "Japanese", "South Korean", "Australian", "American", "Canadian",
    "Uruguayan", "Chilean", "Mexican", "Polish", "Czech",
    "Turkish", "Austrian", "Swiss", "Scottish", "Welsh",
    "Irish", "Moroccan", "Algerian", "Egyptian", "Ivorian",
]

# First names and last names for generation
FIRST_NAMES = [
    "Luca", "Marco", "James", "Carlos", "Ahmed", "Pierre", "Jan", "Oscar",
    "David", "Lucas", "Felix", "Mateo", "Leo", "Hugo", "Alex", "Daniel",
    "Kai", "Rayan", "Omar", "Sven", "Erik", "Noah", "Ethan", "Oliver",
    "Mohammed", "Yusuf", "Victor", "Samuel", "Rafael", "Gabriel",
    "Bruno", "Enzo", "Theo", "Malik", "Nabil", "Andre", "Stefan",
    "Tomas", "Ivan", "Nico", "Kevin", "Julian", "Florian", "Emre",
    "Takumi", "Kenji", "Min-Jun", "Ji-Sung", "Tyler", "Ryan",
]

LAST_NAMES = [
    "Silva", "Martinez", "Muller", "Johnson", "Smith", "Garcia", "Lopez",
    "Williams", "Brown", "Jones", "Taylor", "Anderson", "Thomas", "White",
    "Harris", "Clark", "Rodriguez", "Lewis", "Walker", "Hall",
    "Fernandez", "Santos", "Costa", "Oliveira", "Sousa", "Ribeiro",
    "Torres", "Hernandez", "Diaz", "Moreno", "Romero", "Alvarez",
    "Schmidt", "Schneider", "Fischer", "Weber", "Wagner", "Becker",
    "Rossi", "Russo", "Ferrari", "Esposito", "Bianchi", "Romano",
    "Dupont", "Martin", "Bernard", "Petit", "Robert", "Richard",
    "Okafor", "Diallo", "Toure", "Mane", "Salah", "Hakimi",
    "Tanaka", "Kim", "Park", "Chen", "Van Dijk", "De Jong",
]

POSITIONS = {
    "goalkeeper": ["Goalkeeper"],
    "defender": ["Centre-Back", "Left-Back", "Right-Back"],
    "midfielder": ["Central Midfielder", "Defensive Midfielder", "Attacking Midfielder"],
    "forward": ["Centre-Forward", "Left Winger", "Right Winger"],
}


def _generate_player_name(rng: random.Random) -> str:
    return f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"


def _generate_dob(rng: random.Random, min_age: int = 17, max_age: int = 38) -> date:
    today = date(2026, 11, 1)
    age = rng.randint(min_age, max_age)
    dob = today.replace(year=today.year - age) - timedelta(days=rng.randint(0, 364))
    return dob


def _compute_age(dob: date) -> int:
    today = date(2026, 11, 1)
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


def _market_value(age: int, quality: float, rng: random.Random) -> float:
    """
    Generate a market value based on age and quality factor.
    Young + high quality = expensive. Old + low quality = cheap.
    """
    # Peak value age around 25-27
    age_factor = max(0.1, 1.0 - abs(age - 26) * 0.06)
    base = quality * age_factor * 50_000_000  # Max ~50M for quality=1.0 at peak age
    noise = rng.uniform(0.7, 1.3)
    return max(100_000, round(base * noise, -4))  # Round to nearest 10K


def _clamp(value: float, lo: float = 0.0, hi: float = 100.0) -> float:
    return max(lo, min(hi, value))


def generate_season_stats(
    position_group: str, quality: float, age: int, rng: random.Random
) -> dict:
    """
    Generate realistic season stats for a player based on their position and quality.
    Quality is a 0-1 factor representing overall ability.
    """
    # Minutes: established players play more
    max_minutes = 3420  # 38 games * 90 minutes
    experience_factor = min(1.0, (age - 17) / 8)  # Younger = fewer minutes
    base_minutes = int(max_minutes * (0.3 + 0.7 * quality * experience_factor) * rng.uniform(0.5, 1.0))
    minutes = max(90, min(max_minutes, base_minutes))
    appearances = max(1, minutes // 80)
    p90_factor = minutes / 90.0 if minutes > 0 else 1.0

    stats = {
        "minutes_played": minutes,
        "appearances": appearances,
    }

    if position_group == "goalkeeper":
        stats.update({
            "goals": 0, "assists": rng.randint(0, 2),
            "passes_completed_pct": _clamp(rng.gauss(72 + quality * 18, 5), 50, 95),
            "tackles": rng.randint(0, 5),
            "yellow_cards": rng.randint(0, 4),
            "red_cards": 1 if rng.random() < 0.05 else 0,
        })
    elif position_group == "defender":
        goals = max(0, int(rng.gauss(quality * 4, 1.5)))
        assists = max(0, int(rng.gauss(quality * 4, 2)))
        tackles = max(0, int(rng.gauss(40 + quality * 50, 15)))
        interceptions = max(0, int(rng.gauss(30 + quality * 40, 12)))
        stats.update({
            "goals": goals, "assists": assists,
            "xg": round(max(0, goals + rng.gauss(0, 0.8)), 2),
            "xa": round(max(0, assists + rng.gauss(0, 0.5)), 2),
            "passes_completed": max(0, int(rng.gauss(1200 + quality * 800, 300))),
            "passes_attempted": 0,  # Computed later
            "passes_completed_pct": _clamp(rng.gauss(78 + quality * 14, 4), 55, 96),
            "key_passes": max(0, int(rng.gauss(quality * 20, 8))),
            "progressive_passes": max(0, int(rng.gauss(quality * 80, 25))),
            "through_balls": max(0, int(rng.gauss(quality * 5, 3))),
            "long_balls_completed_pct": _clamp(rng.gauss(45 + quality * 20, 8), 20, 80),
            "crosses": max(0, int(rng.gauss(quality * 30, 12))),
            "progressive_carries": max(0, int(rng.gauss(quality * 40, 15))),
            "dribbles_completed": max(0, int(rng.gauss(quality * 25, 10))),
            "dribbles_completed_pct": _clamp(rng.gauss(50 + quality * 25, 10), 20, 90),
            "tackles": tackles,
            "interceptions": interceptions,
            "blocks": max(0, int(rng.gauss(20 + quality * 25, 10))),
            "clearances": max(0, int(rng.gauss(50 + quality * 60, 20))),
            "aerial_duels_won": max(0, int(rng.gauss(30 + quality * 50, 15))),
            "aerial_duels_won_pct": _clamp(rng.gauss(50 + quality * 25, 10), 20, 90),
            "shots": max(0, int(rng.gauss(quality * 15, 5))),
            "shots_on_target": 0,
            "yellow_cards": max(0, int(rng.gauss(4 + quality * 2, 2))),
            "red_cards": 1 if rng.random() < 0.08 else 0,
            "fouls_committed": max(0, int(rng.gauss(20 + quality * 15, 8))),
            "fouls_drawn": max(0, int(rng.gauss(10 + quality * 15, 6))),
        })
    elif position_group == "midfielder":
        goals = max(0, int(rng.gauss(quality * 10, 3)))
        assists = max(0, int(rng.gauss(quality * 10, 3)))
        stats.update({
            "goals": goals, "assists": assists,
            "xg": round(max(0, goals + rng.gauss(0, 1.5)), 2),
            "xa": round(max(0, assists + rng.gauss(0, 1.2)), 2),
            "passes_completed": max(0, int(rng.gauss(1500 + quality * 1000, 400))),
            "passes_attempted": 0,
            "passes_completed_pct": _clamp(rng.gauss(80 + quality * 12, 4), 60, 96),
            "key_passes": max(0, int(rng.gauss(quality * 50, 15))),
            "progressive_passes": max(0, int(rng.gauss(quality * 120, 35))),
            "through_balls": max(0, int(rng.gauss(quality * 15, 6))),
            "long_balls_completed_pct": _clamp(rng.gauss(50 + quality * 20, 8), 25, 85),
            "crosses": max(0, int(rng.gauss(quality * 35, 15))),
            "progressive_carries": max(0, int(rng.gauss(quality * 70, 25))),
            "dribbles_completed": max(0, int(rng.gauss(quality * 45, 15))),
            "dribbles_completed_pct": _clamp(rng.gauss(50 + quality * 25, 10), 20, 90),
            "tackles": max(0, int(rng.gauss(30 + quality * 40, 12))),
            "interceptions": max(0, int(rng.gauss(20 + quality * 35, 10))),
            "blocks": max(0, int(rng.gauss(10 + quality * 15, 6))),
            "clearances": max(0, int(rng.gauss(10 + quality * 20, 8))),
            "aerial_duels_won": max(0, int(rng.gauss(15 + quality * 25, 10))),
            "aerial_duels_won_pct": _clamp(rng.gauss(45 + quality * 20, 12), 15, 85),
            "shots": max(0, int(rng.gauss(quality * 40, 12))),
            "shots_on_target": 0,
            "yellow_cards": max(0, int(rng.gauss(4 + quality * 3, 2))),
            "red_cards": 1 if rng.random() < 0.05 else 0,
            "fouls_committed": max(0, int(rng.gauss(18 + quality * 12, 7))),
            "fouls_drawn": max(0, int(rng.gauss(15 + quality * 20, 8))),
        })
    else:  # forward
        goals = max(0, int(rng.gauss(quality * 22, 5)))
        assists = max(0, int(rng.gauss(quality * 10, 3)))
        stats.update({
            "goals": goals, "assists": assists,
            "xg": round(max(0, goals + rng.gauss(0, 2.5)), 2),
            "xa": round(max(0, assists + rng.gauss(0, 1.0)), 2),
            "passes_completed": max(0, int(rng.gauss(800 + quality * 600, 250))),
            "passes_attempted": 0,
            "passes_completed_pct": _clamp(rng.gauss(72 + quality * 15, 5), 50, 92),
            "key_passes": max(0, int(rng.gauss(quality * 40, 12))),
            "progressive_passes": max(0, int(rng.gauss(quality * 60, 20))),
            "through_balls": max(0, int(rng.gauss(quality * 12, 5))),
            "long_balls_completed_pct": _clamp(rng.gauss(40 + quality * 18, 10), 15, 75),
            "crosses": max(0, int(rng.gauss(quality * 40, 15))),
            "progressive_carries": max(0, int(rng.gauss(quality * 90, 30))),
            "dribbles_completed": max(0, int(rng.gauss(quality * 60, 20))),
            "dribbles_completed_pct": _clamp(rng.gauss(48 + quality * 25, 10), 15, 85),
            "tackles": max(0, int(rng.gauss(10 + quality * 15, 6))),
            "interceptions": max(0, int(rng.gauss(5 + quality * 12, 5))),
            "blocks": max(0, int(rng.gauss(3 + quality * 8, 4))),
            "clearances": max(0, int(rng.gauss(3 + quality * 8, 4))),
            "aerial_duels_won": max(0, int(rng.gauss(10 + quality * 30, 12))),
            "aerial_duels_won_pct": _clamp(rng.gauss(40 + quality * 25, 12), 10, 85),
            "shots": max(0, int(rng.gauss(quality * 80, 20))),
            "shots_on_target": 0,
            "yellow_cards": max(0, int(rng.gauss(3 + quality * 2, 2))),
            "red_cards": 1 if rng.random() < 0.03 else 0,
            "fouls_committed": max(0, int(rng.gauss(12 + quality * 10, 6))),
            "fouls_drawn": max(0, int(rng.gauss(20 + quality * 25, 10))),
        })

    # Compute derived fields
    if stats.get("passes_completed", 0) > 0:
        pct = stats.get("passes_completed_pct", 80) / 100
        stats["passes_attempted"] = int(stats["passes_completed"] / max(pct, 0.3))

    if stats.get("shots", 0) > 0:
        sot_pct = _clamp(rng.gauss(30 + quality * 20, 8), 10, 70) / 100
        stats["shots_on_target"] = max(0, int(stats["shots"] * sot_pct))
        stats["shots_on_target_pct"] = round(
            stats["shots_on_target"] / stats["shots"] * 100 if stats["shots"] > 0 else 0, 1
        )

    # Per-90 stats
    if p90_factor > 0:
        stats["goals_per_90"] = round(stats.get("goals", 0) / p90_factor, 2)
        stats["assists_per_90"] = round(stats.get("assists", 0) / p90_factor, 2)
        stats["xg_per_90"] = round(stats.get("xg", 0) / p90_factor, 2) if stats.get("xg") else None
        stats["xa_per_90"] = round(stats.get("xa", 0) / p90_factor, 2) if stats.get("xa") else None
        stats["key_passes_per_90"] = round(stats.get("key_passes", 0) / p90_factor, 2)
        stats["progressive_passes_per_90"] = round(stats.get("progressive_passes", 0) / p90_factor, 2)
        stats["progressive_carries_per_90"] = round(stats.get("progressive_carries", 0) / p90_factor, 2)
        stats["tackles_per_90"] = round(stats.get("tackles", 0) / p90_factor, 2)
        stats["interceptions_per_90"] = round(stats.get("interceptions", 0) / p90_factor, 2)
        stats["crosses_per_90"] = round(stats.get("crosses", 0) / p90_factor, 2)

    return stats


def generate_all_data(num_players: int = 2000, seed: int = RANDOM_SEED) -> dict:
    """
    Generate the full mock dataset.

    Returns:
        {
            "clubs": [list of club dicts],
            "players": [list of player dicts],
            "season_stats": [list of season stat dicts],
            "valuations": [list of valuation dicts],
        }
    """
    rng = random.Random(seed)

    clubs_data = []
    players_data = []
    stats_data = []
    valuations_data = []

    club_id = 1
    player_id = 1

    # Create clubs
    club_map = {}  # club_name -> club_id
    for league_name, league_info in LEAGUES.items():
        for club_name in league_info["clubs"]:
            club_map[club_name] = club_id
            clubs_data.append({
                "club_id": club_id,
                "name": club_name,
                "league": league_name,
                "country": league_info["country"],
            })
            club_id += 1

    # Distribute players across clubs
    all_clubs = list(club_map.items())
    players_per_club = num_players // len(all_clubs)
    remaining = num_players - players_per_club * len(all_clubs)

    # Position distribution per club: ~3 GK, ~8 DEF, ~8 MID, ~6 FWD ≈ 25
    position_dist = [
        ("goalkeeper", max(1, players_per_club // 8)),
        ("defender", max(2, int(players_per_club * 0.32))),
        ("midfielder", max(2, int(players_per_club * 0.32))),
        ("forward", max(1, int(players_per_club * 0.24))),
    ]

    used_names = set()

    for club_name, cid in all_clubs:
        league = next(
            ln for ln, li in LEAGUES.items() if club_name in li["clubs"]
        )

        for pos_group, count in position_dist:
            for _ in range(count):
                if player_id > num_players:
                    break

                # Generate unique name
                name = _generate_player_name(rng)
                while name in used_names:
                    name = _generate_player_name(rng)
                used_names.add(name)

                dob = _generate_dob(rng)
                age = _compute_age(dob)
                quality = _clamp(rng.gauss(0.5, 0.2), 0.05, 0.98)
                position = rng.choice(POSITIONS[pos_group])
                mv = _market_value(age, quality, rng)

                players_data.append({
                    "player_id": player_id,
                    "name": name,
                    "date_of_birth": dob.isoformat(),
                    "age": age,
                    "nationality": rng.choice(NATIONALITIES),
                    "position": position,
                    "position_group": pos_group,
                    "height_cm": rng.randint(165, 200) if pos_group != "goalkeeper" else rng.randint(182, 200),
                    "foot": rng.choice(["Right", "Right", "Right", "Left", "Left", "Both"]),
                    "current_club_id": cid,
                    "current_club_name": club_name,
                    "image_url": None,
                })

                # Season stats
                season_stat = generate_season_stats(pos_group, quality, age, rng)
                season_stat["player_id"] = player_id
                season_stat["season"] = "2025-2026"
                season_stat["competition"] = league
                stats_data.append(season_stat)

                # Valuations (current + 1-2 historical)
                valuations_data.append({
                    "player_id": player_id,
                    "date": "2026-09-01",
                    "market_value_eur": mv,
                })
                # Historical valuation
                if rng.random() < 0.7:
                    hist_mv = mv * rng.uniform(0.4, 1.2)
                    valuations_data.append({
                        "player_id": player_id,
                        "date": "2025-09-01",
                        "market_value_eur": round(hist_mv, -4),
                    })

                player_id += 1

    return {
        "clubs": clubs_data,
        "players": players_data,
        "season_stats": stats_data,
        "valuations": valuations_data,
    }


if __name__ == "__main__":
    # Generate and print summary
    data = generate_all_data()
    print(f"Generated {len(data['clubs'])} clubs")
    print(f"Generated {len(data['players'])} players")
    print(f"Generated {len(data['season_stats'])} season stat records")
    print(f"Generated {len(data['valuations'])} valuation records")

    # Position group distribution
    from collections import Counter
    pos_counts = Counter(p["position_group"] for p in data["players"])
    print(f"Position distribution: {dict(pos_counts)}")
