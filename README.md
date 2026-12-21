# Assignment Backend

A Flask API where students keep track of their own assignments and due dates.

## Run it locally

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

## Not built yet

Docker and deployment are planned next.
