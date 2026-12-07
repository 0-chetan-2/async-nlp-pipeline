```markdown
# Async NLP Pipeline

An asynchronous document processing and extractive summarization pipeline built with **FastAPI**, **PostgreSQL**, **Redis**, **Celery**, **Sumy (LexRank Map-Reduce)**, and a lightweight single-page **HTML5/CSS/Vanilla JS** web UI.

The system accepts `.pdf` and `.txt` documents via a REST API or web interface, validates and stores them locally, records a `PENDING` task in PostgreSQL, enqueues the job in Redis, processes it asynchronously via a Celery worker, persists the summary and metadata to PostgreSQL, and serves real-time status polling and results back to the client.

---

## Project Status

### Completed

- [x] Project foundation & environment configuration
- [x] FastAPI application with health & database readiness endpoints
- [x] PostgreSQL & Redis integration (Dockerized local services)
- [x] SQLAlchemy ORM models with callable UTC timestamps & Alembic migrations
- [x] Task lifecycle state machine (`PENDING` → `PROCESSING` → `SUCCESS` / `FAILED`)
- [x] Document upload API (`POST /api/v1/documents`) with file type, empty-file, and size validation
- [x] Local file storage & cleanup
- [x] Celery worker & Redis task queue
- [x] Transient vs. permanent failure classification & retry handling
- [x] `.txt` and `.pdf` text extraction, cleaning, and chunking
- [x] Map-Reduce extractive summarization (`sumy-lexrank-mapreduce-v1`)
- [x] Result persistence & idempotency checks (`GET /api/v1/tasks/{task_id}`)
- [x] Single-page web UI (`/ui`) with live health check, drag-and-drop upload, polling, copy-to-clipboard, and `localStorage` job history
- [x] End-to-end verification across Swagger UI (`/docs`) and Web UI (`/ui`)

### Current Phase

**Phase 7 — Full-Stack Completion & End-to-End Validation: COMPLETE**

---

## Architecture

```text
                       Client (Browser / API)
                        |                  |
            GET /ui     |                  |  POST /api/v1/documents
        (Static HTML)   |                  |  GET  /api/v1/tasks/{task_id}
                        v                  v
                     +------------------------+
                     |        FastAPI         |
                     +---+----------------+---+
                         |                |
             Save file   |                |  Create PENDING task
                         v                v
                 +---------------+  +------------+
                 | Local Storage |  | PostgreSQL |
                 +---------------+  +-----+------+
                                          |
                              Enqueue     |
                              task_id     v
                                    +------------+
                                    |   Redis    |
                                    |   Broker   |
                                    +-----+------+
                                          |
                                          v
                                    +------------+
                                    |   Celery   |
                                    |   Worker   |
                                    +-----+------+
                                          |
                              PROCESSING  |
                                          v
                     +----------------------------------------+
                     |              NLP Service               |
                     |  Extract -> Clean -> Chunk -> LexRank  |
                     |      (sumy-lexrank-mapreduce-v1)       |
                     +--------------------+-------------------+
                                          |
                         Persist summary  |  Update status
                         & chunk_count    v  (SUCCESS / FAILED)
                                    +------------+
                                    | PostgreSQL |
                                    +------------+

```

---

## Tech Stack

* **Backend & API:** Python, FastAPI, Uvicorn, Pydantic
* **Task Queue & Broker:** Celery, Redis
* **Database & Migrations:** PostgreSQL, SQLAlchemy, Alembic
* **NLP & Extraction:** Sumy (LexRank Map-Reduce), PyPDF / plain-text extractors
* **Frontend:** Semantic HTML5, Modern CSS, Vanilla JavaScript (served via FastAPI `StaticFiles` at `/ui`)
* **Infrastructure:** Docker (PostgreSQL & Redis containers)

---

## API & Web Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/` | Root service status check (`{"message": "Async NLP Pipeline", "status": "running"}`) |
| `GET` | `/health` | Application liveness check |
| `GET` | `/health/db` | PostgreSQL connectivity check |
| `GET` | `/ui` | Single-page web frontend for uploading documents and viewing summaries |
| `GET` | `/docs` | Interactive OpenAPI / Swagger UI documentation |
| `POST` | `/api/v1/documents` | Upload a `.pdf` or `.txt` file (`multipart/form-data`); returns `202 Accepted` with `task_id` |
| `GET` | `/api/v1/tasks/{task_id}` | Poll task status (`PENDING`, `PROCESSING`, `SUCCESS`, `FAILED`) and retrieve summary results |

---

## Local Setup & Running

### 1. Start PostgreSQL & Redis (Docker)

```bash
docker compose up -d

```

### 2. Configure Environment & Run Migrations

Create a `.env` file with your database and Redis connection URLs (`DATABASE_URL`, `REDIS_URL=redis://localhost:6379/0`), then apply migrations:

```bash
alembic upgrade head

```

### 3. Start the FastAPI Server

```bash
uvicorn app.main:app --reload

```

### 4. Start the Celery Worker

*(On Windows, include `--pool=solo`)*

```bash
celery -A app.workers worker --loglevel=info --pool=solo

```

### 5. Access the Application

* **Web Frontend:** `http://127.0.0.1:8000/ui`
* **Swagger API Docs:** `http://127.0.0.1:8000/docs`

```

```