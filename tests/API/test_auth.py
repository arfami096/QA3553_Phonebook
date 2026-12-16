from dataclasses import replace

import pytest

from utils.api_data import build_user

pytestmark = pytest.mark.api


# ---------------------------- REGISTRATION ----------------------------
def test_registration_success(api):
    user = build_user()

    response = api.register(user)

    assert response.status_code == 200, f"got {response.status_code}: {response.text}"
    token = response.json()["token"]
    assert isinstance(token, str) and token, "token must be a non-empty string"
    assert token.count(".") == 2, "Expected JWT: three dot-separated segments"


def test_registration_duplicate_user(api):
    user = build_user()
    first = api.register(user)
    assert first.status_code == 200, f"got {first.status_code}: {first.text}"

    second = api.register(user)

    assert second.status_code == 409, f"got {second.status_code}: {second.text}"


@pytest.mark.parametrize(
    "field, bad_value",
    [
        ("username", "not-an-email"),
        ("username", ""),
        ("password", ""),
        ("password", "123"),  # password rules are not specified in Swagger: if 200 is returned, clarify requirements
    ],
    ids=["email without @", "empty email", "empty password", "short password"],
)
def test_registration_invalid_data(api, field, bad_value):
    user = build_user()
    payload = {"username": user.email, "password": user.password}
    payload[field] = bad_value

    response = api.register_raw(payload)

    assert response.status_code == 400, f"got {response.status_code}: {response.text}"


@pytest.mark.parametrize("missing_field", ["username", "password"])
def test_registration_missing_field(api, missing_field):
    user = build_user()
    payload = {"username": user.email, "password": user.password}
    payload.pop(missing_field)

    response = api.register_raw(payload)

    assert response.status_code == 400, f"got {response.status_code}: {response.text}"


# ------------------------------- LOGIN -------------------------------
def test_login_success(api, api_session_user):
    response = api.login(api_session_user.user)

    assert response.status_code == 200, f"got {response.status_code}: {response.text}"
    token = response.json()["token"]
    assert isinstance(token, str) and token.count(".") == 2


def test_login_wrong_password(api, api_session_user):
    wrong = replace(api_session_user.user, password="WrongPassword999!")

    response = api.login(wrong)

    assert response.status_code == 401, f"got {response.status_code}: {response.text}"


def test_login_unknown_user(api):
    response = api.login(build_user())  # this user was never registered

    assert response.status_code == 401, f"got {response.status_code}: {response.text}"


def test_login_token_gives_access_to_contacts(api, api_session_user):
    """Login token works on a protected endpoint."""
    token = api.login(api_session_user.user).json()["token"]

    response = api.get_contacts(token)

    assert response.status_code == 200, f"got {response.status_code}: {response.text}"
