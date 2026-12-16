import uuid
from dataclasses import replace

import pytest

from utils.api_asserts import assert_contact_matches
from utils.api_data import build_contact, random_phone

pytestmark = pytest.mark.api

# Known discrepancy with Swagger: API returns 403 without token instead of 401.
# strict=True: once the bug is fixed and test unexpectedly passes (XPASS), fail the run as a reminder to remove xfail.
BUG_NO_TOKEN_403 = pytest.mark.xfail(
    reason="BUG: request without token returns 403, Swagger specifies 401", strict=True
)
BAD_TOKENS = [
    pytest.param(None, id="no token", marks=BUG_NO_TOKEN_403),
    pytest.param("incorrect_token_999", id="invalid token"),
]

# Known discrepancy with Swagger: duplicate contact is created again instead of returning 409.
BUG_DUPLICATE_CONTACT = pytest.mark.xfail(
    reason="BUG: duplicate contact created (200), Swagger specifies 409 Duplicate contact fields",
    strict=True,
)

# Known discrepancy with Swagger: non-existent contact returns 400 instead of 404.
BUG_NOT_FOUND_400 = pytest.mark.xfail(
    reason="BUG: non-existent id returns 400, Swagger specifies 404", strict=True
)


# ------------------------------ CREATE ------------------------------
def test_add_contact_success(api, token, contacts_to_cleanup):
    contact = build_contact()
    contacts_to_cleanup.append(contact.email)

    response = api.add_contact(contact, token)

    assert response.status_code == 200, f"got {response.status_code}: {response.text}"  # Swagger specifies 200, not 201
    assert "message" in response.json()
    # POST does not return id, so verify persistence via contact list
    saved = api.find_contact(contact.email, token)
    assert saved is not None, "Contact did not appear in list after creation"
    assert_contact_matches(saved, contact)


@pytest.mark.parametrize("bad_token", BAD_TOKENS)
def test_add_contact_unauthorized(api, bad_token):
    response = api.add_contact(build_contact(), bad_token)

    assert response.status_code == 401, f"got {response.status_code}: {response.text}"


@pytest.mark.parametrize("missing_field", ["name", "lastName", "address"])
def test_add_contact_missing_required_field(api, token, contacts_to_cleanup, missing_field):
    contact = build_contact()
    contacts_to_cleanup.append(contact.email)  # clean up if API erroneously creates contact
    payload = contact.to_payload()
    payload.pop(missing_field)

    response = api.add_contact_raw(payload, token)

    assert response.status_code == 400, f"got {response.status_code}: {response.text}"


@pytest.mark.parametrize(
    "bad_phone",
    ["", "abc", "123456789", "1" * 16, "+1234567890"],
    ids=["empty", "letters", "9 digits", "16 digits", "with plus"],
)
def test_add_contact_invalid_phone(api, token, contacts_to_cleanup, bad_phone):
    contact = build_contact(phone=bad_phone)
    contacts_to_cleanup.append(contact.email)

    response = api.add_contact(contact, token)

    assert response.status_code == 400, f"got {response.status_code}: {response.text}"


@pytest.mark.parametrize("length", [10, 15], ids=["min 10 digits", "max 15 digits"])
def test_add_contact_phone_boundaries(api, token, contacts_to_cleanup, length):
    contact = build_contact(phone=random_phone(length))
    contacts_to_cleanup.append(contact.email)

    response = api.add_contact(contact, token)

    assert response.status_code == 200, f"got {response.status_code}: {response.text}"


@BUG_DUPLICATE_CONTACT
def test_add_duplicate_contact(api, token, contacts_to_cleanup):
    contact = build_contact()
    contacts_to_cleanup.append(contact.email)
    first = api.add_contact(contact, token)
    assert first.status_code == 200, f"got {first.status_code}: {first.text}"

    second = api.add_contact(contact, token)

    assert second.status_code == 409, f"got {second.status_code}: {second.text}"


# ------------------------------- READ -------------------------------
def test_get_contacts_contains_created_contact(api, token, api_created_contact):
    response = api.get_contacts(token)

    assert response.status_code == 200, f"got {response.status_code}: {response.text}"
    contacts = response.json()["contacts"]
    assert isinstance(contacts, list)
    assert api_created_contact.id in [item["id"] for item in contacts]


def test_get_contacts_response_structure(api, token, api_created_contact):
    """Contract: created contact response includes all required Swagger fields."""
    saved = api.find_contact(api_created_contact.email, token)

    expected_keys = {"id", "name", "lastName", "email", "phone", "address", "description"}
    assert expected_keys <= set(saved), f"Missing fields: {expected_keys - set(saved)}"


@pytest.mark.parametrize("bad_token", BAD_TOKENS)
def test_get_contacts_unauthorized(api, bad_token):
    response = api.get_contacts(bad_token)

    assert response.status_code == 401, f"got {response.status_code}: {response.text}"


# ------------------------------ UPDATE ------------------------------
def test_update_contact_success(api, token, api_created_contact):
    # PUT replaces full contact: send all fields, update only phone
    updated = replace(api_created_contact, phone=random_phone())

    response = api.update_contact(updated, token)

    assert response.status_code == 200, f"got {response.status_code}: {response.text}"
    saved = api.find_contact(updated.email, token)
    assert saved is not None
    assert_contact_matches(saved, updated)  # phone updated, other fields unchanged


@pytest.mark.parametrize("missing_field", ["name", "lastName", "address"])
def test_update_contact_missing_required_field(api, token, api_created_contact, missing_field):
    payload = api_created_contact.to_payload(with_id=True)
    payload.pop(missing_field)

    response = api.update_contact_raw(payload, token)

    assert response.status_code == 400, f"got {response.status_code}: {response.text}"


def test_update_contact_invalid_phone(api, token, api_created_contact):
    updated = replace(api_created_contact, phone="abc")

    response = api.update_contact(updated, token)

    assert response.status_code == 400, f"got {response.status_code}: {response.text}"


@BUG_NOT_FOUND_400
def test_update_contact_not_found(api, token, api_created_contact):
    missing = replace(api_created_contact, id=str(uuid.uuid4()))

    response = api.update_contact(missing, token)

    assert response.status_code == 404, f"got {response.status_code}: {response.text}"


@pytest.mark.parametrize("bad_token", BAD_TOKENS)
def test_update_contact_unauthorized(api, api_created_contact, bad_token):
    response = api.update_contact(api_created_contact, bad_token)

    assert response.status_code == 401, f"got {response.status_code}: {response.text}"


# ------------------------------- DELETE ------------------------------
def test_delete_contact_success(api, token, api_created_contact):
    response = api.delete_contact(api_created_contact.id, token)

    assert response.status_code == 200, f"got {response.status_code}: {response.text}"
    assert api.find_contact(api_created_contact.email, token) is None, "Contact still present in list after deletion"


@BUG_NOT_FOUND_400
def test_delete_contact_not_found(api, token):
    response = api.delete_contact(str(uuid.uuid4()), token)

    assert response.status_code == 404, f"got {response.status_code}: {response.text}"


@pytest.mark.parametrize("bad_token", BAD_TOKENS)
def test_delete_contact_unauthorized(api, api_created_contact, bad_token):
    response = api.delete_contact(api_created_contact.id, bad_token)

    assert response.status_code == 401, f"got {response.status_code}: {response.text}"
