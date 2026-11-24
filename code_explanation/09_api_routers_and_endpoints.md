# Architectural Deep-Dive: REST API Layer & Router Orchestration

## 1. Module Overview
- **Source Files**: 
  - `backend/app/main.py`
  - `backend/app/routers/rank.py`, `players.py`, `auth.py`, `profiles.py`, `shortlist.py`, `stats.py`, `scouting.py`
- **Component Purpose**: Exposes modular RESTful HTTP contracts, coordinates dependency injection, manages the application lifespan (startup ETL / shutdown), enforces CORS, and formats structured JSON responses.

---

## 2. What The Code Is
- **`app/main.py`**:
  - FastAPI central application orchestrator with `lifespan` context manager.
  - Registers 7 specialized domain routers.
  - Automatically generates OpenAPI / Swagger 3.0 interactive documentation at `/docs` and ReDoc at `/redoc`.
- **Router Breakdown**:
  - `POST /rank`: Core ranking engine endpoint with filter and weight inputs.
  - `GET /players`: Paginated player directory with case-insensitive substring searching.
  - `GET /players/{id}`: Detailed player profile with season metrics and valuation history.
  - `GET /stats`: Stat registry metadata endpoint powering dynamic UI controls.
  - `POST /scouting/search`: Natural language intelligence pipeline.
  - `POST /scouting/report`: Evidence-grounded report synthesis.
  - `GET /scouting/similar/{id}`: Cosine similarity vector search.
  - `GET /scouting/undervalued`: Machine learning market inefficiency detector.
  - `POST /auth/*`: JWT authentication, token issuance, and Bcrypt password hashing.
  - `GET/POST /profiles`: Saved scouting recipes and formulas.
  - `GET/POST /shortlist`: Personal recruitment shortlists and scout notes.

---

## 3. Why The Code Works
```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Check database state & auto-seed if empty
    init_db()
    db = SessionLocal()
    try:
        if db.query(Player).count() == 0:
            run_etl(num_players=2000)
    finally:
        db.close()
    
    # Train / load ML model on startup
    model = get_value_model()
    if not model.is_trained:
        ...
    yield
    # Shutdown logic
```
- **Self-Healing Zero-Configuration Startup**: The `lifespan` hook automatically inspects the database on application launch. If the database is clean or newly cloned, it runs the ETL pipeline and trains the ML model in the background before serving the first request. The user or evaluator never has to manually run setup scripts.
- **RESTful Resource Separation**: Rather than packing all endpoints into one giant file, each domain entity has its own isolated router file. If player search needs optimization, only `routers/players.py` is touched without risking regressions in authentication or ranking.

---

## 4. Why Not The Other Code? (Alternative Architecture Analysis)

| Alternative Approach | Why We Did Not Choose It | Technical Limitation / Risk |
| :--- | :--- | :--- |
| **Flask or Django** | Older Python web frameworks | Flask lacks built-in asynchronous concurrency and automatic Pydantic request validation. Django is excessively heavy and monolithic for an API-centric microservice architecture. |
| **Monolithic single-file API (`app.py` with 1500 lines)** | Putting all routes in `main.py` | Unmaintainable spaghetti code. Violates the Single Responsibility Principle and creates git merge conflicts across teams. |
| **Cookie-based sessions** | Storing session state on the server | Breaks horizontal scaling. If multiple API container replicas run behind a load balancer, sticky sessions or Redis session stores are required. JWT tokens are completely stateless. |

---

## 5. Why We Thought Of It
FastAPI was selected because it combines Python type hints with exceptional asynchronous throughput (powered by Starlette and Uvicorn) and generates live interactive documentation automatically. Any judge or developer can open `http://localhost:8000/docs` in their browser and immediately execute real API calls with interactive JSON schemas.

---

## 6. Questions The Judge Can Ask & Winning Answers

### Q1: "How does FastAPI handle asynchronous requests?"
> **Winning Answer**: 
> "FastAPI runs on top of Starlette and AnyIO using an Asynchronous Server Gateway Interface (ASGI) event loop driven by Uvicorn. For computationally heavy synchronous tasks like our scoring engine and ML training, FastAPI delegates execution to an internal AnyIO worker thread pool, preventing CPU-bound calculations from blocking the asynchronous event loop."

### Q2: "How is cross-origin resource sharing (CORS) configured?"
> **Winning Answer**: 
> "We implement FastAPI's `CORSMiddleware` configured with an explicit allowlist of authorized origins read from environment variables (`CORS_ORIGINS`). This permits our frontend application running on `localhost:3000` or `127.0.0.1` to access API resources while preventing arbitrary third-party websites from making unauthorized cross-origin requests."

### Q3: "What HTTP status codes does the API return on errors?"
> **Winning Answer**: 
> "We follow strict RFC 7231 REST semantics:
> - `200 OK`: Successful retrieval or ranking execution.
> - `201 Created`: Successful user registration or profile creation.
> - `400 Bad Request`: Unknown stat names or semantic errors.
> - `401 Unauthorized`: Missing or expired JWT bearer tokens.
> - `404 Not Found`: Non-existent player IDs or profiles.
> - `422 Unprocessable Entity`: Malformed JSON or schema constraint violations caught by Pydantic."
