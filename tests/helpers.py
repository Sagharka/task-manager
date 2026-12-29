PASSWORD = "test-password"


def register(client, username="sara", **changes):
    user = {
        "username": username,
        "email": f"{username}@example.com",
        "password": PASSWORD,
        **changes,
    }
    return client.post("/auth/register", json=user)


def log_in(client, username="sara", password=PASSWORD):
    # The login endpoint takes form fields, not JSON
    return client.post(
        "/auth/token", data={"username": username, "password": password}
    )


def auth_headers(client, username="sara"):
    """Register a user, log in and return the header for protected endpoints."""
    register(client, username)
    token = log_in(client, username).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
