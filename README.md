# Project Management RAG System — Amna Module

This package contains the code changes for Amna's Project & Task Management responsibility. It is a standalone module prepared for integration with the shared project repository.

## Included
- Project and task CRUD, project archive/restore, progress recalculation
- Team-member CRUD and validated task assignment
- Filtering, full-text-like SQL search across title/description, overdue filtering and pagination
- Dashboard metrics including planned/on-hold/completed projects, pending tasks, priority distribution, workload and recent tasks
- Structured SQL retrieval returning JSON-safe dictionaries with `source_ref` and `source_type`
- Alembic initial schema migration and pytest API/retrieval tests
- React frontend with dashboard activity, project details, task details, advanced filters, Kanban drag-and-drop and team-member assignment

## PostgreSQL configuration

This project uses PostgreSQL only. SQLite is not used for application runtime or tests.

Create a `.env` file in the repository root (same level as `backend` and `frontend`). Copy the values from `backend/.env.example` and replace them with your existing PostgreSQL connection URL. Do not commit `.env`. The backend loads this file automatically.

Required:
```env
DATABASE_URL=postgresql+psycopg://username:password@host:5432/database_name
```

For tests, configure a separate PostgreSQL database and add:
```env
TEST_DATABASE_URL=postgresql+psycopg://username:password@host:5432/project_management_test
```
The test database name must contain `test`; tests refuse to run against a database without that marker.

## Run from repository root (PowerShell)
Terminal 1 (backend):
```powershell
python -m venv backend\.venv
.\backend\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
Push-Location backend
alembic upgrade head
Pop-Location
uvicorn app.main:app --app-dir backend --reload
```

Terminal 2 (frontend):
```powershell
cd frontend
npm install
npm run dev
```

The backend runs at `http://localhost:8000`; Swagger is at `http://localhost:8000/docs`; frontend runs at `http://localhost:5173`.

## Migrations
Run from the repository root after configuring `.env`:
```powershell
Push-Location backend
alembic upgrade head
Pop-Location
```
The application does not create tables automatically. Alembic creates and evolves the PostgreSQL schema. Back up existing data before applying migrations. If a previous SQLite database exists, it is not used or migrated by this PostgreSQL configuration.

## Tests
Tests require a dedicated PostgreSQL database configured with `TEST_DATABASE_URL` in the root `.env`. From repository root:
```powershell
python -m pytest backend/tests
```


## API highlights
- `/api/projects` — CRUD, search, pagination, archived filter
- `/api/projects/{id}/archive` and `/restore`
- `/api/tasks` — CRUD, filters: project, assignee ID/name, status, priority, search, overdue, pagination
- `/api/team-members` — team member CRUD
- `/api/dashboard/summary` — complete dashboard metrics
- `/api/rag/structured/projects-by-name`
- `/api/rag/structured/overdue-tasks`
- `/api/rag/structured/projects-without-tasks`
- `/api/rag/structured/member-most-pending-tasks`
- `/api/rag/structured/project-statistics`
- `/api/rag/structured/workload-summary`

## Huda integration contract
This package uses a local `TeamMember` table so Amna's module is independently testable. During joint integration, Huda and Amna must decide whether this model maps to Huda's existing User table. If a shared user table exists, replace the local `TeamMember` foreign key with the agreed shared user model and migrate the schema; do not keep duplicate identity tables. Retrieval results expose stable `source_ref` values such as `task:42` and `project:8` for the shared RAG layer.

## Remaining integration boundaries
Authentication/authorization and mapping the local TeamMember model to Huda's shared user table require the team's final contract. Tailwind/shadcn is not introduced; the existing CSS design is retained. Run the tests and frontend build in your environment before claiming runtime verification.


## Integrated modules
- **Amna** – Project & Task Management UI (Dashboard, Projects, Tasks, Kanban Board, Workload).
- **Huda** – AI Chat / RAG UI (sidebar: *AI Assistant*) and Activity History. The assistant uses a project selector fed from the live project list and calls `POST /api/rag/chat`.
- Both frontends are one Vite + React + TypeScript app (`frontend/src/App.tsx`, `frontend/src/components/AIAssistant.tsx`). The backend is one FastAPI app; every router is mounted under `/api`.
- RAG setup: `pip install -r backend/requirements.txt`, enable the pgvector extension (done automatically on startup/migration), set `GROQ_API_KEY` in `.env`, then index existing data once, e.g. `python -c "from app.database import SessionLocal; from app.rag.indexing import index_all_records as i; print(i(SessionLocal()))"` from `backend/`.
