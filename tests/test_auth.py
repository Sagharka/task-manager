from app import auth
from tests.helpers import auth_headers, log_in, register


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200


def test_register_log_in_and_read_profile(client):
    registered = register(client)
    assert registered.status_code == 201
    profile = {"id": 1, "username": "sara", "email": "sara@example.com"}
    assert registered.json() == profile  # no password and no hash

    login = log_in(client)
    assert login.status_code == 200
    assert login.json()["token_type"] == "bearer"

    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    me = client.get("/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json() == profile


def test_duplicate_username_or_email_returns_409(client):
    register(client)
    expected = {
        "error": "DuplicateError",
        "message": "Username or email already registered",
        "status_code": 409,
    }
    same_username = register(client, email="other@example.com")
    same_email = register(client, "other", email="sara@example.com")
    for response in (same_username, same_email):
        assert response.status_code == 409
        assert response.json() == expected


def test_invalid_registration_returns_422(client):
    for changes in (
        {"username": "ab"},
        {"email": "not-an-email"},
        {"password": "short"},
        {"password": "x" * 73},
        {"password": "س" * 37},  # 37 characters, but 74 bytes
    ):
        response = register(client, **changes)
        assert response.status_code == 422
        assert "detail" in response.json()


def test_password_of_exactly_72_bytes_works(client):
    password = "x" * 72
    assert register(client, password=password).status_code == 201
    assert log_in(client, password=password).status_code == 200


def test_wrong_login_returns_401(client):
    register(client)
    assert log_in(client, password="wrong-password").status_code == 401
    assert log_in(client, username="nobody").status_code == 401


def test_invalid_or_expired_token_returns_401(client, monkeypatch):
    invalid = {"Authorization": "Bearer not-a-token"}
    assert client.get("/auth/me", headers=invalid).status_code == 401

    monkeypatch.setattr(auth, "ACCESS_TOKEN_EXPIRE_MINUTES", -1)
    expired = auth_headers(client)
    assert client.get("/auth/me", headers=expired).status_code == 401
