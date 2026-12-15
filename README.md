# Async NLP Pipeline

An asynchronous document processing and extractive summarization service built with **FastAPI**, **PostgreSQL**, **Redis**, **Celery**, **Sumy (LexRank Map-Reduce)**, and a lightweight **HTML5/CSS/Vanilla JS** single-page web UI.

Users upload `.pdf` or `.txt` files via the REST API or web interface. The service validates and stores the file locally, creates a `PENDING` job record in PostgreSQL, enqueues the task in Redis, runs Map-Reduce extractive summarization on a background Celery worker, and serves real-time status polling and results back to the client.

---

## Key Features

- **Asynchronous Task Lifecycle:** State-machine tracking (`PENDING` → `PROCESSING` → `SUCCESS` / `FAILED`) backed by PostgreSQL, SQLAlchemy ORM (with callable UTC timestamps), and Alembic migrations.
- **Resilient Background Processing:** Redis-brokered Celery workers with transient vs. permanent failure classification, automated retries, and task idempotency checks.
- **Map-Reduce Extractive Summarization:** Text extraction, cleaning, and chunking for `.txt` and `.pdf` documents powered by `sumy-lexrank-mapreduce-v1`.
- **Validated File Ingestion:** REST endpoint (`POST /api/v1/documents`) enforcing file type, non-empty content, and size constraints alongside automated local file cleanup.
- **Single-Page Web UI (`/ui`):** Zero-framework frontend featuring live service health indicators, drag-and-drop uploads, real-time status polling, one-click summary copying, and `localStorage` job history.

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

- **Backend & API:** Python, FastAPI, Uvicorn, Pydantic
- **Task Queue & Broker:** Celery, Redis
- **Database & Migrations:** PostgreSQL, SQLAlchemy, Alembic
- **NLP & Extraction:** Sumy (LexRank Map-Reduce), PyPDF, plain-text extractors
- **Frontend:** Semantic HTML5, CSS3, Vanilla JavaScript (served via FastAPI `StaticFiles` at `/ui`)
- **Infrastructure:** Docker & Docker Compose (PostgreSQL and Redis)

---

## API & Web Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Root service status (`{"message": "Async NLP Pipeline", "status": "running"}`) |
| `GET` | `/health` | Application liveness probe |
| `GET` | `/health/db` | PostgreSQL database readiness probe |
| `GET` | `/ui` | Single-page web UI for uploading documents and viewing summaries |
| `GET` | `/docs` | Interactive OpenAPI / Swagger UI documentation |
| `POST` | `/api/v1/documents` | Upload a `.pdf` or `.txt` file (`multipart/form-data`); returns `202 Accepted` with `task_id` |
| `GET` | `/api/v1/tasks/{task_id}` | Poll task status (`PENDING`, `PROCESSING`, `SUCCESS`, `FAILED`) and fetch results |

---

## Local Setup & Running

### 1. Start PostgreSQL & Redis

```bash
docker compose up -d
```

### 2. Install Dependencies

Create and activate a virtual environment, then install project requirements:

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure Environment & Run Migrations

Create a `.env` file in the project root with your connection strings:

```env
DATABASE_URL=postgresql://user:password@localhost:5432/nlp_pipeline
REDIS_URL=redis://localhost:6379/0
```

Apply the database schema migrations:

```bash
alembic upgrade head
```

### 4. Start the FastAPI Server

```bash
uvicorn app.main:app --reload
```

### 5. Start the Celery Worker

In a separate terminal (with your virtual environment activated):

```bash
# macOS / Linux
celery -A app.workers worker --loglevel=info

# Windows
celery -A app.workers worker --loglevel=info --pool=solo
```

### 6. Access the Application

- **Web Frontend:** `http://127.0.0`
- **Swagger API Docs:** `http://127.0.0`

---

## Project Status

**Phase 7 — Full-Stack Completion & End-to-End Validation: COMPLETE**

All core milestones—including API validation, Dockerized PostgreSQL/Redis services, Celery retry/failure classification, Map-Reduce LexRank summarization, and end-to-end verification across `/docs` and `/ui`—are implemented and verified.
