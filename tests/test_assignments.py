import pytest

from tests.helpers import auth_headers


@pytest.fixture
def alice(client):
    return auth_headers(client, "alice")


@pytest.fixture
def bob(client):
    return auth_headers(client, "bob")


def create(client, headers, **fields):
    body = {"title": "Final review", **fields}
    return client.post("/assignments", headers=headers, json=body)


def test_full_crud_for_the_owner(client, alice):
    created = create(client, alice, due_date="2026-12-31")
    assert created.status_code == 201
    url = f"/assignments/{created.get_json()['id']}"

    assert client.get(url, headers=alice).get_json() == created.get_json()

    updated = client.put(url, headers=alice, json={"completed": True})
    assert updated.status_code == 200
    assert updated.get_json()["completed"] is True
    assert updated.get_json()["title"] == "Final review"
    assert client.get(url, headers=alice).get_json()["completed"] is True

    assert client.delete(url, headers=alice).status_code == 204
    assert client.get(url, headers=alice).status_code == 404


def test_another_user_gets_404_and_changes_nothing(client, alice, bob):
    created = create(client, alice).get_json()
    url = f"/assignments/{created['id']}"

    responses = [
        client.get(url, headers=bob),
        client.put(url, headers=bob, json={"title": "Hacked"}),
        client.delete(url, headers=bob),
    ]
    for response in responses:
        assert response.status_code == 404
        assert response.get_json()["code"] == "ASSIGNMENT_NOT_FOUND"

    assert client.get(url, headers=alice).get_json() == created
    assert client.get("/assignments", headers=bob).get_json()["items"] == []


def test_every_assignment_route_needs_a_token(client):
    for method, url in [
        ("get", "/assignments"),
        ("post", "/assignments"),
        ("get", "/assignments/1"),
        ("put", "/assignments/1"),
        ("delete", "/assignments/1"),
    ]:
        assert getattr(client, method)(url).status_code == 401


@pytest.mark.parametrize(
    "body",
    [
        None,
        {},
        {"description": "no title"},
        {"title": "   "},
        {"title": "x" * 151},
        {"title": "ok", "user_id": 99},
        {"title": "ok", "due_date": "tomorrow"},
        {"title": "ok", "completed": "yes"},
    ],
)
def test_bad_create_is_400(client, alice, body):
    response = client.post("/assignments", headers=alice, json=body)
    assert response.status_code == 400
    assert response.get_json()["code"] == "INVALID_INPUT"


def test_missing_assignment_is_404(client, alice):
    for assignment_id in (99999, 99999999999):
        url = f"/assignments/{assignment_id}"
        assert client.get(url, headers=alice).status_code == 404


def test_pagination(client, alice, bob):
    for number in range(12):
        create(client, alice, title=f"Assignment {number}")
    create(client, bob)

    first = client.get("/assignments", headers=alice).get_json()
    assert len(first["items"]) == 10
    assert first["pagination"] == {"page": 1, "per_page": 10, "total": 12, "pages": 2}

    last = client.get("/assignments?page=2", headers=alice).get_json()
    assert [a["title"] for a in last["items"]] == ["Assignment 10", "Assignment 11"]

    beyond = client.get("/assignments?page=99", headers=alice)
    assert beyond.status_code == 200
    assert beyond.get_json()["items"] == []


@pytest.mark.parametrize("query", ["page=0", "per_page=0", "per_page=51", "page=abc"])
def test_bad_pagination_is_400(client, alice, query):
    response = client.get(f"/assignments?{query}", headers=alice)
    assert response.status_code == 400
