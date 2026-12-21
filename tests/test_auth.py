import pytest

from app.models import User
from tests.helpers import PASSWORD, auth_headers, login, register


def test_register_hides_and_hashes_the_password(client):
    response = register(client, "alice")
    assert response.status_code == 201
    assert set(response.get_json()) == {"id", "username", "role", "created_at"}

    user = User.query.filter_by(username="alice").one()
    assert user.role == "user"
    assert user.password_hash != PASSWORD
    assert user.password_hash.startswith("scrypt:")


def test_duplicate_username_is_409(client):
    register(client, "alice")
    response = register(client, "  alice  ")
    assert response.status_code == 409
    assert response.get_json()["code"] == "USERNAME_EXISTS"


@pytest.mark.parametrize(
    "body, code",
    [
        ([], "INVALID_JSON"),
        ({"password": PASSWORD}, "MISSING_FIELD"),
        ({"username": "alice"}, "MISSING_FIELD"),
        ({"username": "alice", "password": PASSWORD, "role": "admin"}, "UNEXPECTED_FIELD"),
        ({"username": "  a ", "password": PASSWORD}, "INVALID_USERNAME"),
        ({"username": 123, "password": PASSWORD}, "INVALID_USERNAME"),
        ({"username": "alice", "password": "short"}, "INVALID_PASSWORD"),
    ],
)
def test_bad_registration_is_400(client, body, code):
    response = client.post("/register", json=body)
    assert response.status_code == 400
    assert response.get_json()["code"] == code


def test_wrong_password_and_unknown_user_look_the_same(client):
    register(client, "alice")
    wrong = login(client, "alice", "WrongPass123!")
    unknown = login(client, "nobody")
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.get_json() == unknown.get_json()


def test_missing_token_is_401(client):
    response = client.get("/users/me")
    assert response.status_code == 401
    assert response.get_json()["code"] == "TOKEN_MISSING"


def test_tampered_token_is_401(client):
    headers = auth_headers(client, "alice")
    header, payload, signature = headers["Authorization"].split(".")
    flipped = ("A" if signature[0] != "A" else "B") + signature[1:]
    response = client.get(
        "/users/me", headers={"Authorization": f"{header}.{payload}.{flipped}"}
    )
    assert response.status_code == 401
    assert response.get_json()["code"] == "TOKEN_INVALID"


def test_expired_token_is_401(app, client):
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = -1
    response = client.get("/users/me", headers=auth_headers(client, "alice"))
    assert response.status_code == 401
    assert response.get_json()["code"] == "TOKEN_EXPIRED"


def test_profile_update_allows_username_only(client):
    headers = auth_headers(client, "alice")
    ok = client.patch("/users/me", headers=headers, json={"username": "alice2"})
    assert ok.status_code == 200
    assert ok.get_json()["username"] == "alice2"

    blocked = client.patch("/users/me", headers=headers, json={"role": "admin"})
    assert blocked.status_code == 400
    assert client.get("/users/me", headers=headers).get_json()["role"] == "user"


def test_profile_cannot_take_an_existing_username(client):
    register(client, "bob")
    headers = auth_headers(client, "alice")
    response = client.patch("/users/me", headers=headers, json={"username": "bob"})
    assert response.status_code == 409


def test_admin_route_401_403_200(app, client):
    assert client.get("/admin/ping").status_code == 401
    user = auth_headers(client, "alice")
    assert client.get("/admin/ping", headers=user).status_code == 403

    result = app.test_cli_runner().invoke(
        args=["create-admin", "--username", "boss", "--password", PASSWORD]
    )
    assert result.exit_code == 0
    token = login(client, "boss").get_json()["access_token"]
    admin = {"Authorization": f"Bearer {token}"}
    assert client.get("/admin/ping", headers=admin).status_code == 200
