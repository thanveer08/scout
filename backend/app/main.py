"""
AI Scout — Main FastAPI Application

This is the entry point. It:
  1. Creates the FastAPI app with metadata.
  2. Configures CORS for frontend access.
  3. Registers all API routers.
  4. Initialises the database and loads data on startup.
"""

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import get_settings
from app.database import init_db, SessionLocal
from app.models import *  # noqa: F401 — ensure all models are registered

# Import routers
from app.routers import rank, players, auth, profiles, shortlist, stats, scouting

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Startup/shutdown lifecycle.
    On startup: create tables and populate with mock data if empty.
    """
    # --- Startup ---
    print("🍌⚽ Bananas Football Intelligence starting up...")
    init_db()

    # Check if database is empty, if so populate with authentic real-world players
    db = SessionLocal()
    try:
        from app.models.player import Player
        player_count = db.query(Player).count()
        if player_count == 0:
            print("📊 Database empty — running ETL to ingest top real-world players...")
            from app.data.etl import run_etl
            run_etl(num_players=3000)
            print(f"✅ Database populated with authentic real-world players!")
        else:
            print(f"📊 Database has {player_count:,} authentic real-world players — skipping ETL.")
    finally:
        db.close()

    # Try to load/train the ML model
    try:
        from app.services.ml_service import get_value_model
        model = get_value_model()
        if not model.is_trained:
            print("🤖 Training market value model...")
            from app.routers.rank import _build_player_dicts
            db = SessionLocal()
            try:
                players_data = _build_player_dicts(db, {"min_minutes": 450}, "2025-2026")
                if players_data:
                    metrics = model.train(players_data)
                    model.save()
                    print(f"✅ Model trained! R²={metrics.get('r2', 'N/A')}, MAE=€{metrics.get('mae', 'N/A'):,.0f}")
            finally:
                db.close()
    except Exception as e:
        print(f"⚠️  ML model training skipped: {e}")

    print("🚀 Bananas is ready!")
    print(f"📖 API docs: http://localhost:8000/docs")
    yield

    # --- Shutdown ---
    print("👋 Bananas shutting down...")


# ===== Create FastAPI App =====

app = FastAPI(
    title="Bananas",
    description=(
        "Bananas — AI-Powered Football Scouting & Intelligence Platform.\n\n"
        "Search for players using natural language, rank them with custom formulas, "
        "discover undervalued players with ML, and generate evidence-grounded reports.\n\n"
        "**Key Features:**\n"
        "- 🔍 Natural language scouting search\n"
        "- 📊 Custom weighted ranking engine\n"
        "- 🤖 ML-powered market value estimation\n"
        "- 📝 AI-generated scouting reports\n"
        "- 👥 Similar player discovery\n"
        "- 💾 Saved scouting profiles & shortlists\n"
    ),
    version=settings.app_version,
    lifespan=lifespan,
)

# ===== CORS Middleware =====
# allow_origin_regex=".*" ensures both local file:// (Origin: null) and any localhost/network origin are permitted
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=".*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===== Register Routers =====
app.include_router(rank.router)
app.include_router(players.router)
app.include_router(auth.router)
app.include_router(profiles.router)
app.include_router(shortlist.router)
app.include_router(stats.router)
app.include_router(scouting.router)

# ===== Mount Frontend Static Files =====
_frontend_candidates = [
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frontend")),
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend")),
    "/app/frontend",
]
frontend_dir = next((p for p in _frontend_candidates if os.path.exists(p)), None)
if frontend_dir:
    app.mount("/dashboard", StaticFiles(directory=frontend_dir, html=True), name="frontend")


# ===== Root & Favicon Endpoints =====
from fastapi.responses import Response, RedirectResponse

@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    """Return an SVG soccer ball favicon."""
    svg_icon = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><text y=".9em" font-size="90">⚽</text></svg>'
    return Response(content=svg_icon, media_type="image/svg+xml")

@app.get("/", tags=["Root"])
def root(request: Request):
    """Redirect browser visitors directly to the Bananas dashboard; return JSON overview for API clients."""
    accept = request.headers.get("accept", "")
    if "text/html" in accept:
        return RedirectResponse(url="/dashboard/")
    return {
        "name": "Bananas",
        "version": settings.app_version,
        "description": "Bananas — AI-Powered Football Scouting & Intelligence Platform",
        "dashboard": "/dashboard/",
        "docs": "/docs",
        "endpoints": {
            "rank_players": "POST /rank",
            "search_players": "GET /players",
            "player_detail": "GET /players/{id}",
            "stats_registry": "GET /stats",
            "natural_language_search": "POST /scouting/search",
            "scouting_report": "POST /scouting/report",
            "similar_players": "GET /scouting/similar/{player_id}",
            "undervalued_players": "GET /scouting/undervalued",
            "register": "POST /auth/register",
            "login": "POST /auth/login",
            "profiles": "GET /profiles",
            "shortlist": "GET /shortlist",
        },
    }


@app.get("/health", tags=["Root"])
def health_check():
    """Health check for deployment monitoring."""
    db = SessionLocal()
    try:
        from app.models.player import Player
        count = db.query(Player).count()
        return {"status": "healthy", "players_in_db": count}
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}
    finally:
        db.close()
