# SHOMEI AI

**Evidence-grounded financial investigation and reconciliation.**

SHOMEI AI is an in-development platform for organizing financial documents, reconciling transaction records, and supporting investigations with traceable evidence. The repository brings together a React frontend, a FastAPI backend, document-processing and agent modules, and optional blockchain integration.

> **Project status:** This project is under active development. Features, integrations, and deployment configuration may change. The included Docker Compose setup is for local development, not production.

## What’s in the project

- **Document workflows** — upload and manage financial documents through the API and frontend.
- **Reconciliation** — compare transaction records and expose results for investigation.
- **Investigation agents** — modules for intake triage, document understanding, entity resolution, active investigation, and contradiction review.
- **Evidence and audit models** — organize supporting records and review history around investigation workflows.
- **Blockchain integration** — optional EVM-oriented components for audit-integrity experiments; enable and configure separately.
- **Web application** — React and TypeScript interface with authentication and dashboard views.

The repository includes backend routes for authentication, users, organizations, documents, and reconciliation. AI provider credentials and blockchain network settings are optional and must be configured for workflows that depend on them.

## Technology

| Area | Technologies |
| --- | --- |
| Frontend | React 18, TypeScript, Vite, Tailwind CSS |
| API | Python 3.11, FastAPI, Pydantic |
| Data | PostgreSQL, SQLAlchemy, Alembic |
| Background work | Redis, Celery |
| Document and AI components | PaddleOCR, Google Generative AI, LangGraph |
| Blockchain | Web3.py, EVM-compatible networks |
| Local development | Docker Compose, MinIO |

## Repository layout

```text
backend/             FastAPI application, migrations, tests, and worker
frontend/            React and TypeScript application
blockchain/          Blockchain project area
ml/                  Model training and evaluation code
infrastructure/      Container and deployment support files
docs/                Project documentation
docker-compose.yml   Local development services
.env.example         Example application configuration
```

## Quick start with Docker Compose

### Prerequisites

- Docker Desktop or Docker Engine with the Compose plugin
- Git

### Start the stack

```bash
git clone https://github.com/gagan2105/SHOMEI-AI.git
cd SHOMEI-AI
docker compose up --build
```

The development stack starts PostgreSQL, Redis, MinIO, the API, Celery worker and scheduler, and the Vite frontend. The first build may take several minutes because backend dependencies include OCR and document-processing packages.

Open:

- Frontend: <http://localhost:5173>
- API health: <http://localhost:8000/health>
- API documentation: <http://localhost:8000/docs> (development mode)
- MinIO console: <http://localhost:9001>

To start the optional local blockchain node as well:

```bash
docker compose --profile blockchain up --build
```

Stop the services with `Ctrl+C`, or run `docker compose down` in another terminal. To also remove local database and object-storage data, run `docker compose down --volumes`; this permanently deletes those local volumes.

## Run components locally

For development outside containers, start the required PostgreSQL, Redis, and S3-compatible storage services first.

### Backend

Requires Python 3.11 or newer.

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item ..\.env.example .env
```

Edit `backend/.env` before starting the API. Set `SECRET_KEY` to a unique value of at least 32 characters and configure service URLs for your local environment.

```powershell
uvicorn app.main:app --reload
```

### Frontend

Requires Node.js 20 or newer.

```powershell
cd frontend
npm install
npm run dev
```

The frontend development server is available at <http://localhost:5173>. Its API URL is configured through the Vite environment; the Docker Compose setup supplies the local API URL.

## Configuration

`.env.example` documents the available backend settings. At minimum, configure:

- `SECRET_KEY` — required; use a random secret of at least 32 characters.
- `DATABASE_URL` and `DATABASE_URL_SYNC` — PostgreSQL connection strings.
- `REDIS_URL`, `CELERY_BROKER_URL`, and `CELERY_RESULT_BACKEND` — Redis connections.
- `STORAGE_ENDPOINT`, `STORAGE_ACCESS_KEY`, and `STORAGE_SECRET_KEY` — S3-compatible object storage.
- `GEMINI_API_KEY` — optional; required for features that call the configured Gemini provider.
- `BLOCKCHAIN_ENABLED`, `BLOCKCHAIN_RPC_URL`, and related values — optional; only needed for blockchain workflows.

Never commit real credentials or use the Compose development credentials in a production environment.

## Tests and checks

Backend tests:

```powershell
cd backend
python -m pytest
```

Frontend tests and production build:

```powershell
cd frontend
npm test
npm run build
```

Some backend tests and integrations may require configured services.

## Security and deployment

The Compose file contains development defaults and exposes local service ports. The MinIO initialization service also configures anonymous download access for its development bucket. Do not expose this stack to untrusted networks or use these settings for production. Before deploying, review authentication, storage access policies, secrets management, network exposure, and provider configuration for your environment.

## License

No license file is currently included. All rights are reserved unless the repository owner specifies otherwise. If you plan to use, modify, or redistribute this project, confirm the applicable licensing terms first.
