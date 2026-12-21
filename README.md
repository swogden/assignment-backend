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

`/login` returns an `access_token` that lasts one hour. Send it with each request:

    Authorization: Bearer <access_token>

Create an administrator from the command line. There is no public route for it:

    flask --app wsgi create-admin

## Errors

Every error has the same shape:

    {"code": "TOKEN_MISSING", "message": "Authentication token is required."}

## Tests

    python -m pytest

## Not built yet

Assignments and Docker are planned next.
