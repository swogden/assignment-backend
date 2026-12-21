"""Check a running copy of the API, the way a grader would.

    python check_live.py http://localhost:8000
    python check_live.py https://your-app.onrender.com
"""

import json
import secrets
import sys
import urllib.error
import urllib.request


def call(method, path, body=None, token=None):
    headers = {"Content-Type": "application/json", "User-Agent": "check-live"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(BASE + path, data, headers, method=method)
    try:
        # A sleeping free Render app can take about a minute to answer.
        with urllib.request.urlopen(request, timeout=120) as response:
            status, text = response.status, response.read()
    except urllib.error.HTTPError as error:
        status, text = error.code, error.read()
    try:
        return status, json.loads(text) if text else None
    except ValueError:
        return status, text.decode(errors="replace")[:200]


def check(label, result, expected):
    status, body = result
    passed = status == expected
    RESULTS.append(passed)
    print(f"{'PASS' if passed else 'FAIL'}  {status} (expected {expected})  {label}")
    if not passed:
        print("      ", body)
    return body if passed else {}


def new_user():
    account = {
        "username": "check_" + secrets.token_hex(5),
        "password": secrets.token_urlsafe(16),
    }
    check("Register a new user", call("POST", "/register", account), 201)
    return check("Log in", call("POST", "/login", account), 200).get("access_token")


if len(sys.argv) != 2:
    sys.exit(__doc__)
BASE = sys.argv[1].rstrip("/")
RESULTS = []

try:
    check("Health check", call("GET", "/health"), 200)
    user_a, user_b = new_user(), new_user()
    made = call("POST", "/assignments", {"title": "Live check"}, user_a)
    url = f"/assignments/{check('User A creates an assignment', made, 201).get('id')}"
    check("User A reads it", call("GET", url, token=user_a), 200)
    check("User B is refused", call("GET", url, token=user_b), 404)
    check("User B cannot delete it", call("DELETE", url, token=user_b), 404)
    check("No token is refused", call("GET", url), 401)
    check("Normal user is not an admin", call("GET", "/admin/ping", token=user_a), 403)
    check("User A updates it", call("PUT", url, {"completed": True}, user_a), 200)
    check("User A deletes it", call("DELETE", url, token=user_a), 204)
except urllib.error.URLError as error:
    sys.exit(f"Could not reach {BASE}: {error.reason}")

print(f"\n{sum(RESULTS)} of {len(RESULTS)} checks passed")
sys.exit(0 if all(RESULTS) else 1)
