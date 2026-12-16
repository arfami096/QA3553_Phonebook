import warnings
from types import SimpleNamespace

import pytest

from utils.api_data import build_contact, build_user
from utils.contact_api import ContactApi


@pytest.fixture(scope="session")
def api():
    """Single stateless API client for the entire test run."""
    return ContactApi()


@pytest.fixture(scope="session")
def api_session_user(api):
    """User is registered ONCE per test session (scope="session") rather than before every test.

    This avoids creating excessive users and speeds up tests. Users cannot be deleted via API
    (no such endpoint in Swagger), so extra registrations would remain in the database.
    Each user has isolated contacts, so test isolation is preserved.
    """
    user = build_user()
    response = api.register(user)
    assert response.status_code == 200, (
        f"Test user registration failed: {response.status_code} {response.text!r}\n"
        f"Request sent to: {response.request.method} {response.url}\n"
        f"Check API_URL: it should contain only the host, without path"
    )
    session_user = SimpleNamespace(user=user, token=response.json()["token"])

    yield session_user

    # Cleanup check: no contacts should remain for this user after all tests.
    # If any remain, a test failed to clean up: warn and clear them.
    leftovers = api.get_contacts(session_user.token)
    if leftovers.status_code == 200 and leftovers.json().get("contacts"):
        contacts = leftovers.json()["contacts"]
        names = ", ".join(f"{c.get('name')} {c.get('lastName')} <{c.get('email')}>" for c in contacts)
        warnings.warn(f"Contacts remained after test run ({len(contacts)}): {names}", stacklevel=1)
        api.clear_contacts(session_user.token)


@pytest.fixture
def token(api_session_user):
    return api_session_user.token


@pytest.fixture
def contacts_to_cleanup(api, token):
    """For tests that create contacts directly. Append the contact email to the list,
    and after the test (even if it fails) the contact will be deleted."""
    emails: list[str] = []
    yield emails
    for email in emails:
        for contact in api.find_contacts(email, token):  # multiple duplicates may exist
            api.delete_contact(contact["id"], token)


@pytest.fixture
def api_created_contact(api, token):
    """Contact created via API BEFORE the test and deleted AFTER it. Precondition for read/update/delete tests."""
    contact = build_contact()
    response = api.add_contact(contact, token)
    assert response.status_code == 200, f"Failed to create contact: {response.status_code} {response.text}"

    saved = api.find_contact(contact.email, token)
    assert saved is not None, "Contact was created but not found in list"
    contact.id = saved["id"]

    yield contact

    # teardown: 404 is acceptable if the test already deleted the contact
    response = api.delete_contact(contact.id, token)
    if response.status_code not in (200, 404):
        print(f"Failed to delete contact {contact.id}: {response.status_code} {response.text}")
