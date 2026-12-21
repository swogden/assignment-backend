PASSWORD = "SecurePass123!"


def register(client, username, password=PASSWORD):
    return client.post("/register", json={"username": username, "password": password})


def login(client, username, password=PASSWORD):
    return client.post("/login", json={"username": username, "password": password})


def auth_headers(client, username):
    """Register a user, log in, and return the header that proves who they are."""
    register(client, username)
    token = login(client, username).get_json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
