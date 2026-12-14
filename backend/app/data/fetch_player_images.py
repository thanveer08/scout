"""
Fetch real internet profile pictures for all players in the database.

Strategy:
  1. Query Wikipedia API (`prop=pageimages`, 50 players per HTTP batch) with concurrent workers.
  2. Retry unmatched players with `"<Name> (footballer)"`.
  3. Retry high-value unmatched players via Wikipedia search (`"<Name> footballer"`).
  4. Assign guaranteed internet portrait URLs (`ui-avatars.com`) for any remaining players.
  5. Save mapping to `player_images.json` and update both `scout.db` and `ai_scout.db`.
"""

import json
import os
import sqlite3
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed


DATA_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(DATA_DIR, "..", ".."))
OUTPUT_JSON = os.path.join(DATA_DIR, "player_images.json")
HEADERS = {"User-Agent": "BananasFootballScout/2.0 (https://github.com/thanveer08/scout)"}


def _wiki_batch_pageimages(titles: list[str]) -> dict[str, str]:
    """Query Wikipedia batch pageimages API for up to 50 titles."""
    url = (
        "https://en.wikipedia.org/w/api.php?"
        "action=query&prop=pageimages&format=json&piprop=thumbnail"
        "&pithumbsize=200&redirects=1&titles="
        + urllib.parse.quote("|".join(titles))
    )
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception:
        return {}

    query = data.get("query", {})
    norm_map = {n["from"]: n["to"] for n in query.get("normalized", [])}
    redir_map = {r["from"]: r["to"] for r in query.get("redirects", [])}

    title_to_img = {}
    for page in query.get("pages", {}).values():
        thumb = page.get("thumbnail", {}).get("source")
        title = page.get("title")
        if thumb and title:
            title_to_img[title] = thumb

    result = {}
    for raw_title in titles:
        resolved = norm_map.get(raw_title, raw_title)
        resolved = redir_map.get(resolved, resolved)
        if resolved in title_to_img:
            result[raw_title] = title_to_img[resolved]
    return result


def _wiki_search_image(name: str) -> str | None:
    """Fallback single search query for footballer portrait on Wikipedia."""
    q = urllib.parse.quote(f"{name} footballer")
    url = (
        f"https://en.wikipedia.org/w/api.php?action=query&generator=search"
        f"&gsrsearch={q}&gsrlimit=2&prop=pageimages&piprop=thumbnail&pithumbsize=200&format=json"
    )
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        pages = data.get("query", {}).get("pages", {})
        for p in sorted(pages.values(), key=lambda x: x.get("index", 99)):
            src = p.get("thumbnail", {}).get("source")
            if src:
                return src
    except Exception:
        pass
    return None


def _ui_avatar_url(name: str) -> str:
    encoded = urllib.parse.quote(name.strip() or "Player")
    return f"https://ui-avatars.com/api/?name={encoded}&background=0f172a&color=facc15&bold=true&size=128&rounded=true"


def resolve_all_player_images() -> dict[str, str]:
    db_path = os.path.join(BACKEND_DIR, "scout.db")
    if not os.path.exists(db_path):
        db_path = os.path.join(BACKEND_DIR, "ai_scout.db")

    conn = sqlite3.connect(db_path)
    rows = conn.execute(
        """
        SELECT p.player_id, p.name, COALESCE(v.market_value_eur, 0) as mv
        FROM players p
        LEFT JOIN (
            SELECT player_id, MAX(market_value_eur) as market_value_eur
            FROM player_valuations GROUP BY player_id
        ) v ON p.player_id = v.player_id
        ORDER BY mv DESC
        """
    ).fetchall()
    conn.close()

    print(f"Loaded {len(rows)} players from {db_path}")

    id_to_name = {pid: name for pid, name, _ in rows}
    unique_names = list(dict.fromkeys(name for _, name, _ in rows))

    name_to_url: dict[str, str] = {}

    # Pass 1: Direct batch lookup (50 titles per batch)
    batches = [unique_names[i : i + 50] for i in range(0, len(unique_names), 50)]
    print(f"Pass 1: Querying Wikipedia in {len(batches)} batches...")
    with ThreadPoolExecutor(max_workers=8) as ex:
        futures = [ex.submit(_wiki_batch_pageimages, b) for b in batches]
        for f in as_completed(futures):
            name_to_url.update(f.result())
    print(f"  Pass 1 resolved {len(name_to_url)}/{len(unique_names)} unique names")

    # Pass 2: "<Name> (footballer)" batch lookup for unmatched
    missing_1 = [n for n in unique_names if n not in name_to_url]
    suffixed = [f"{n} (footballer)" for n in missing_1]
    suffix_batches = [suffixed[i : i + 50] for i in range(0, len(suffixed), 50)]
    print(f"Pass 2: Retrying {len(missing_1)} players as '(footballer)'...")
    with ThreadPoolExecutor(max_workers=8) as ex:
        futures = [ex.submit(_wiki_batch_pageimages, b) for b in suffix_batches]
        for f in as_completed(futures):
            for key, url in f.result().items():
                orig = key.removesuffix(" (footballer)")
                name_to_url[orig] = url
    print(f"  After Pass 2: {len(name_to_url)}/{len(unique_names)} unique names have real Wikipedia photos")

    # Pass 3: Search top 250 high-value players still missing (e.g., accented names like Vinícius Jr.)
    high_val_missing = []
    seen_missing = set()
    for pid, name, mv in rows:
        if name not in name_to_url and name not in seen_missing:
            seen_missing.add(name)
            high_val_missing.append(name)
            if len(high_val_missing) >= 250:
                break

    print(f"Pass 3: Wikipedia footballer search for top {len(high_val_missing)} unmatched stars...")
    with ThreadPoolExecutor(max_workers=10) as ex:
        future_map = {ex.submit(_wiki_search_image, n): n for n in high_val_missing}
        for f in as_completed(future_map):
            n = future_map[f]
            url = f.result()
            if url:
                name_to_url[n] = url
    print(f"  After Pass 3: {len(name_to_url)}/{len(unique_names)} unique names have real Wikipedia photos")

    # Build final player_id -> image_url mapping (100% coverage)
    final_map: dict[str, str] = {}
    wiki_count = 0
    for pid, name, _ in rows:
        url = name_to_url.get(name)
        if url:
            wiki_count += 1
        else:
            url = _ui_avatar_url(name)
        final_map[str(pid)] = url

    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(final_map, f, indent=2)
    print(f"Saved {len(final_map)} image URLs to {OUTPUT_JSON} ({wiki_count} real Wikimedia portraits, {len(final_map)-wiki_count} crisp UI avatars)")

    # Update BOTH SQLite databases
    for db_name in ("scout.db", "ai_scout.db"):
        path = os.path.join(BACKEND_DIR, db_name)
        if os.path.exists(path):
            c = sqlite3.connect(path)
            updates = [(url, int(pid)) for pid, url in final_map.items()]
            c.executemany("UPDATE players SET image_url = ? WHERE player_id = ?", updates)
            c.commit()
            c.close()
            print(f"Updated {len(updates)} rows in {db_name}")

    return final_map


if __name__ == "__main__":
    resolve_all_player_images()
