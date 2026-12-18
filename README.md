<div align="center">
  <h1>SHOMEI AI</h1>
  <p><strong>Evidence-grounded financial investigation and reconciliation.</strong></p>
  <p>
    <a href="https://shomeiai.netlify.app">
      <img src="https://img.shields.io/badge/Live%20Demo-Open%20SHOMEI%20AI-00C7B7?style=for-the-badge&logo=netlify&logoColor=white" alt="Open the SHOMEI AI live demo">
    </a>
  </p>
  <p>
    <img src="https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB" alt="React">
    <img src="https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white" alt="TypeScript">
    <img src="https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white" alt="Vite">
    <img src="https://img.shields.io/badge/Tailwind_CSS-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white" alt="Tailwind CSS">
    <img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI">
    <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
    <img src="https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL">
    <img src="https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker">
  </p>
</div>

SHOMEI AI is an in-development platform for organizing financial documents, reconciling transaction records, and supporting investigations with traceable evidence. The repository brings together a React frontend, a FastAPI backend, document-processing and agent modules, and optional blockchain integration.

> **Project status:** This project is under active development. The live demo currently serves the frontend; API-backed features require a deployed and configured backend. The included Docker Compose setup is for local development, not production.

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

### Deploy the frontend to Netlify

The root `netlify.toml` configures Netlify to build the Vite frontend from `frontend/`, publish its `dist/` directory, and serve client-side routes correctly. Set the Netlify production environment variable `VITE_API_URL` to the deployed backend API base URL (for example, `https://api.example.com/api/v1`) before deploying. Without it, API-dependent features report that the API is not configured; local development continues to use `http://localhost:8000/api/v1`.

## License

No license file is currently included. All rights are reserved unless the repository owner specifies otherwise. If you plan to use, modify, or redistribute this project, confirm the applicable licensing terms first.
