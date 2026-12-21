# Assignment Backend

A Flask API where students keep track of their own assignments and due dates.

**Live:** https://assignment-backend-jwax.onrender.com/health (the first request can take
about a minute while the free server wakes up)

## Run it with Docker

You need Git and Docker Desktop.

1. Get the code:

       git clone https://github.com/swogden/assignment-backend.git
       cd assignment-backend

2. Copy the settings file: `copy .env.example .env` (Mac or Linux: `cp .env.example .env`)
3. Open `.env` and replace the `replace-with` values. Use only letters and numbers in
   the database password.
4. Start the API and its PostgreSQL database:

       docker compose up --build

5. Open http://localhost:8000/health. You should see `{"status":"ok"}`.

Migrations run by themselves each time the app starts. Stop with Ctrl+C, then
`docker compose down`. Your data is kept. `docker compose down -v` deletes it.

## Check a running copy

This registers two throwaway users and tests login, assignments and ownership:

    python check_live.py http://localhost:8000

## Run it without Docker

    python -m venv .venv
    .venv\Scripts\activate          (Mac or Linux: source .venv/bin/activate)
    pip install -r requirements.txt
    copy .env.example .env          (Mac or Linux: cp .env.example .env)
    flask --app wsgi db upgrade
    flask --app wsgi run --debug

Then open http://localhost:5000/health. You should see `{"status":"ok"}`.

## Endpoints

| Method | Path | Who | Success | Errors |
|---|---|---|---|---|
| GET | /health | Anyone | 200 | |
| POST | /register | Anyone | 201 | 400, 409 |
| POST | /login | Anyone | 200 | 400, 401 |
| GET | /users/me | Logged in | 200 | 401 |
| PATCH | /users/me | Logged in | 200 | 400, 401, 409 |
| GET | /admin/ping | Admin | 200 | 401, 403 |
| POST | /assignments | Logged in | 201 | 400, 401 |
| GET | /assignments?page=1&per_page=10 | Logged in | 200 | 400, 401 |
| GET | /assignments/{id} | Owner | 200 | 401, 404 |
| PUT | /assignments/{id} | Owner | 200 | 400, 401, 404 |
| DELETE | /assignments/{id} | Owner | 204 | 401, 404 |

`/login` returns an `access_token` that lasts one hour. Send it with each request:

    Authorization: Bearer <access_token>

Create an administrator from the command line. There is no public route for it:

    flask --app wsgi create-admin

### Assignment fields

| Field | Rules |
|---|---|
| title | Required when creating, 1 to 150 characters |
| description | Optional text |
| due_date | Optional date such as `2026-12-31` |
| completed | true or false, starts as false |

The owner always comes from the token. Asking for another user's assignment gives the
same 404 as one that does not exist, so nobody can discover which ids are in use.

## Errors

Every error has the same shape:

    {"code": "TOKEN_MISSING", "message": "Authentication token is required."}

## Tests

    python -m pytest

## Deployment

The API runs on Render from the same Dockerfile. `render.yaml` describes the web service
and its PostgreSQL database, and Render generates `JWT_SECRET_KEY` itself.

| Variable | Purpose |
|---|---|
| APP_CONFIG | `development`, `testing` or `production` |
| DATABASE_URL | PostgreSQL address. Without it, development uses a local SQLite file |
| JWT_SECRET_KEY | Signs login tokens. Keep it private |

## How it was made

Built for Maestro College BE106 with help from an AI coding assistant.
