# Assignment Backend

A Flask API where students keep track of their own assignments and due dates.

## Run it locally

    python -m venv .venv
    .venv\Scripts\activate          (Mac or Linux: source .venv/bin/activate)
    pip install -r requirements.txt
    copy .env.example .env          (Mac or Linux: cp .env.example .env)
    flask --app wsgi run --debug

Then open http://localhost:5000/health. You should see `{"status":"ok"}`.

## Tests

    python -m pytest

## Not built yet

Accounts, assignments and Docker are planned next.
