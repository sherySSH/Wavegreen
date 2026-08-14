# Working Set

A personal engineering task board built with FastAPI, Vue 3, and PostgreSQL. Tasks are organized by work type and workflow status, with integer-hour time tracking and an audit log for every adjustment.

## Work Types

- Product Support
- Design & Analysis
- Feature Development
- Customer Ops

Each task moves through `Backlog`, `In progress`, `Blocked`, and `Done`.

## Run Locally

Prerequisites: Python 3.11, Node.js 18+, and PostgreSQL 17.

1. Create the database if it does not exist:

   ```bash
   psql -U postgres -c "CREATE DATABASE task_tracker;"
   ```

2. Install and start the backend:

   ```bash
   cd backend
   python3.11 -m venv .venv
   .venv/bin/python -m pip install -r requirements.txt
   .venv/bin/alembic upgrade head
   .venv/bin/uvicorn app.main:app --reload
   ```

3. Install and start the frontend in another terminal:

   ```bash
   cd frontend
   npm install
   npm run dev
   ```

4. Open `http://localhost:5173` and create an account.

The API documentation is available at `http://localhost:8000/docs`.

## Demo Account

Seed a development-only account with representative tasks:

```bash
cd backend
.venv/bin/python -m app.seed_demo
```

Use these credentials at `http://localhost:5173/login`:

- Username: `testuser`
- Password: `Testuser123!`

Running the seed command again resets the demo account password but does not duplicate its tasks. Override the defaults with the `DEMO_USERNAME` and `DEMO_PASSWORD` environment variables. Do not use these credentials in production.

## Docker

Set a non-default JWT secret and start the complete stack:

```bash
SECRET_KEY="replace-with-a-long-random-value" docker compose up --build
```

The frontend runs on `http://localhost:5173`, and the API runs on `http://localhost:8000`.

## Verification

```bash
cd backend
.venv/bin/python -m pytest -q
.venv/bin/ruff check app tests

cd ../frontend
npm run build
npm audit --omit=dev
```

Backend tests use the configured PostgreSQL database and remove their temporary user and tasks after execution.
