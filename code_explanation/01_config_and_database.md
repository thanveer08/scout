# Architectural Deep-Dive: Configuration & Database Infrastructure

## 1. Module Overview
- **Source Files**: 
  - `backend/app/config.py`
  - `backend/app/database.py`
- **Component Purpose**: Centralised environment configuration management and resilient relational database lifecycle orchestration.

---

## 2. What The Code Is
- **`config.py`**: Encapsulates 12-factor application settings using Pydantic's `BaseSettings`. Loads variables from `.env` files or system environment variables with strict runtime type casting and caching via `@lru_cache`.
- **`database.py`**: Establishes the SQLAlchemy ORM engine, connection pooling parameters, declarative declarative base metadata, and the thread-safe database session dependency generator (`get_db`) injected into FastAPI route handlers.

---

## 3. Why The Code Works
```python
# Thread concurrency handling in SQLite
connect_args = {}
if settings.database_url.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(settings.database_url, connect_args=connect_args, echo=settings.debug)
```
- **Concurrency Isolation**: By default, Python's SQLite driver enforces that the connection object can only be accessed by the thread that created it (`check_same_thread=True`). FastAPI processes asynchronous and background thread pool worker requests across multiple threads. Setting `check_same_thread: False` allows FastAPI's asynchronous threadpool to reuse the database connection safely while SQLite itself maintains serialised database writes.
- **Dependency Generator Pattern (`yield db`)**: 
  ```python
  def get_db():
      db = SessionLocal()
      try:
          yield db
      finally:
          db.close()
  ```
  This implements an asynchronous context manager lifecycle. The session is opened when the HTTP request arrives, passed to the route dependency graph, and guaranteed to close in the `finally` block even if an uncaught exception is raised during query execution. This prevents database connection leaks and memory exhaustion.
- **LRU Caching of Config (`@lru_cache`)**: Reads the disk-based `.env` file exactly once into memory on application boot. Successive calls to `get_settings()` return the pre-allocated cached instance in `O(1)` memory lookup time.

---

## 4. Why Not The Other Code? (Alternative Architecture Analysis)

| Alternative Approach | Why We Did Not Choose It | Technical Limitation / Risk |
| :--- | :--- | :--- |
| **`os.environ.get()` directly in routes** | Scattered string lookups with zero validation | No type safety. A typo like `os.environ.get("DB_URLL")` fails silently at runtime. Pydantic `BaseSettings` validates types at startup before accepting traffic. |
| **Raw SQL with `sqlite3` standard library** | Manual string concatenation and cursor handling | Extreme vulnerability to SQL injection attacks; no ORM mapping, no schema migrations, and manual parameter escaping. |
| **Async SQLAlchemy with asyncpg/aiosqlite immediately** | High complexity for initial data science & scoring engine | Async ORM requires `await session.execute()` syntax across the scoring engine, introducing severe mental overhead and debugging friction without meaningful I/O throughput gains on single-file SQLite databases. |
| **Global singleton database session** | Thread collisions and transaction bleeding | If multiple web requests share a single `Session` instance, transactions from User A would commit or rollback User B's uncommitted queries. |

---

## 5. Why We Thought Of It
Football scouting platforms require high operational stability during high-traffic transfer deadlines. Scouts frequently switch environments (local laptops, Docker containers, staging, cloud VMs). A unified configuration class coupled with an ORM abstraction allows effortless migration from local `sqlite:///./ai_scout.db` to enterprise `postgresql://user:pass@host/scout` simply by changing a single environment variable—with zero changes to business logic code.

---

## 6. Questions The Judge Can Ask & Winning Answers

### Q1: "Why are you using SQLite instead of PostgreSQL in production?"
> **Winning Answer**: 
> "Our architecture is intentionally database-agnostic through SQLAlchemy 2.0. We use SQLite for the reference distribution to guarantee zero-dependency, single-command reproducibility for evaluation committees. Because we use SQLAlchemy declarative models and standard SQL expressions, deploying to enterprise PostgreSQL requires changing only the `DATABASE_URL` environment variable in `docker-compose.yml`. SQLite is fully sufficient for sub-second ranking over 100,000 players with our indexing strategy."

### Q2: "What happens if a request crashes midway through a database write?"
> **Winning Answer**: 
> "Our `get_db()` dependency implements the Python generator protocol with an explicit `try...finally` block. If an exception triggers anywhere in the route pipeline, execution jumps to the `finally` block which invokes `db.close()`. Any uncommitted transactions are rolled back by default, preventing dirty reads and table lock starvation."

### Q3: "Is storing database connection credentials in a `.env` file secure?"
> **Winning Answer**: 
> "No credentials are ever committed to version control; our `.gitignore` explicitly excludes `.env`. The project provides `.env.example` as a template. In a production cloud environment, `Pydantic-Settings` reads directly from system environment variables injected by secret management services such as AWS Secrets Manager, HashiCorp Vault, or Google Secret Manager."
