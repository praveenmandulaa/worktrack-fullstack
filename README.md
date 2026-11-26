# WorkTrack — Employee & Task Management System

A local full-stack portfolio project comparing Python/FastAPI and Node.js/Express implementations against a shared PostgreSQL database. The two React dashboards are separate applications, not production microservices.

## Features

- Employee CRUD, search, exact department filtering, sorting, pagination and salary statistics in both editions.
- Department CRUD, task assignment, priority, due dates, status updates and task board in the Python edition.
- JWT authentication (30-minute access tokens), Argon2 password hashing and role-based authorization.
- Layered architecture: routes/controllers → services → repositories → PostgreSQL.
- Python: 65 automated tests passed in the local test run; Node.js: manual API and frontend integration checks.

## Technology stack

| Layer | Python edition | Node.js edition |
| --- | --- | --- |
| Frontend | React, TypeScript, Vite, CSS | React, TypeScript, Vite, CSS |
| Backend | Python 3.13, FastAPI, Uvicorn | Node.js, Express 5, TypeScript |
| Data access | SQLAlchemy, psycopg, Alembic | pg, parameterized SQL |
| Validation | Pydantic | Zod |
| Authentication | PyJWT, pwdlib/Argon2 | jsonwebtoken, argon2 |
| Database | PostgreSQL | Shared PostgreSQL |
| Testing | Pytest, TestClient | Manual API checks |

## Architecture

```mermaid
flowchart TD
  A[React UI :5173] --> B[FastAPI :8000]
  C[React UI :5174] --> D[Express :3000]
  B --> E[(PostgreSQL :5432 / worktrack_db)]
  D --> E
```

Both Vite development servers proxy `/api` to their respective backend. Database changes are shared and visible after refreshing either dashboard.

## Repository layout

```text
worktrack/
  backend/          # FastAPI, Alembic, tests, requirements.txt
  frontend/         # Python edition React dashboard
  node-backend/     # Express TypeScript API
  node-frontend/    # Node edition React dashboard
  coding-practice/  # Optional exercises
  sql-practice/     # Optional SQL exercises
  README.md
```

## Local setup (Windows PowerShell)

Prerequisites: Python 3.13, Node.js (24 used locally), npm, PostgreSQL (18 used locally), Git. Run commands from the repository root unless stated otherwise. Create `worktrack_db` and `worktrack_test_db` in PostgreSQL using pgAdmin or psql. Use a dedicated restricted database role outside local development.

### 1. Python API

```powershell
cd backend
py -3.13 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create `backend/.env` locally (replace placeholders; never commit this file):

```dotenv
APP_NAME=WorkTrack
APP_VERSION=1.0.0
APP_ENV=development
DB_HOST=localhost
DB_PORT=5432
DB_NAME=worktrack_db
DB_USER=postgres
DB_PASSWORD=REPLACE_WITH_LOCAL_PASSWORD
JWT_SECRET_KEY=REPLACE_WITH_RANDOM_SECRET
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Generate a secret using `python -c "import secrets; print(secrets.token_hex(32))"`.

```powershell
alembic upgrade head
python -m uvicorn app.main:app --reload
```

Swagger: http://localhost:8000/docs ; database health: http://localhost:8000/health/database.

### 2. Python React UI (new terminal)

```powershell
cd frontend
npm install
npm run build
npm run dev
```

Open http://localhost:5173.

### 3. Node API (new terminal)

Create `node-backend/.env` locally:

```dotenv
PORT=3000
NODE_ENV=development
DB_HOST=localhost
DB_PORT=5432
DB_NAME=worktrack_db
DB_USER=postgres
DB_PASSWORD=REPLACE_WITH_LOCAL_PASSWORD
JWT_SECRET_KEY=REPLACE_WITH_RANDOM_SECRET
JWT_EXPIRES_IN_MINUTES=30
FRONTEND_URL=http://localhost:5173
```

For this local interoperability demo, use the same JWT secret as the Python backend. Python Alembic migrations must already be applied. The Node UI uses a Vite proxy, so no CORS change is required for local development.

```powershell
cd node-backend
npm install
npm run typecheck
npm run build
npm run dev
# Alternative: npm start (after build)
```

Health: http://localhost:3000/health/database.

### 4. Node React UI (new terminal)

```powershell
cd node-frontend
npm install
npm run typecheck
npm run build
npm run dev
```

Open http://localhost:5174.

### 5. Create a local administrator

Register a disposable local account via `POST /auth/register` in FastAPI Swagger with name, email and a strong password of your choice. Registration assigns the employee role. In your local database only, promote that account using SQL (replace the example email with the one you registered):

```sql
UPDATE users SET role = 'admin' WHERE email = 'admin@example.com';
```

Use the registered email and password in either dashboard. No real credentials are distributed with this repository. Login accepts form fields `username` (email) and `password`; protected requests use `Authorization: Bearer <token>`.

## API reference

| Method | Path | Access |
| --- | --- | --- |
| POST | /auth/register, /auth/login | Public |
| GET | /auth/me | Authenticated |
| GET | /health, /health/database | Public |
| GET | /employees, /employees/stats, /employees/{id} | Admin, manager |
| POST | /employees | Admin, manager |
| PUT | /employees/{id} | Admin, manager |
| DELETE | /employees/{id} | Admin |
| GET | /departments, /departments/{id} | Admin, manager; Python only |
| POST / PUT / DELETE | /departments (ID for update/delete) | Admin; Python only |
| GET | /tasks, /tasks/stats, /tasks/{id} | Admin, manager; Python only |
| POST / PUT | /tasks (ID for update) | Admin, manager; Python only |
| PATCH | /tasks/{id}/status | Admin, manager; Python only |
| DELETE | /tasks/{id} | Admin; Python only |

Example: `GET /employees?page=1&limit=10&search=Node&department=IT&sort=salary&order=desc`.

## Database and security

Tables: users, employees, departments, tasks. Tasks reference employees and creator users with restrictive foreign keys. Employee department is currently a string, not a foreign key. Department deletion has an application-level guard in Python; full normalization is pending. Both backends verify current user roles from the database. Frontend role visibility is not a substitute for server authorization. Tokens are stored in sessionStorage for the local demo.

## Tests

Create `backend/.env.test` with the same settings structure as `.env`, but set `APP_ENV=testing`, `DB_NAME=worktrack_test_db` and a separate random JWT secret. Use a separate test database; tests truncate its application tables. Never point tests at development or production data.

```powershell
cd backend
.\venv\Scripts\Activate.ps1
$env:ENV_FILE = '.env.test'
alembic upgrade head
python -m pytest -v
Remove-Item Env:ENV_FILE -ErrorAction SilentlyContinue
```

Recorded local result: **65 passed, 1 warning**. Node API build and startup, database health, login and employee listing were verified; the Node React employee screen was observed running. Complete automated Node/frontend coverage and production deployment are not claimed.

## Screenshots

Add sanitized screenshots of the Python overview and Node employee directory to `docs/screenshots/` before publishing. Remove personal emails, browser bookmarks, credentials and tokens. The private project PDF is not intended for this repository.

## Roadmap

- Normalize employee department references and enforce referential integrity.
- Add Node and frontend automated tests, task pagination and concurrency controls.
- Improve authentication, rate limiting, audit logs, monitoring, HTTPS and secret management.
- Add Docker and CI/CD; deploy only after production security review.

## Publishing checklist

Exclude `.env`, `.env.test`, virtual environments, `node_modules`, `dist`, coverage, caches, database dumps and private documentation. Review staged files and Git history for secrets before pushing. Rotate any credentials previously exposed. Do not commit real employee data. Choose a license before public distribution.
