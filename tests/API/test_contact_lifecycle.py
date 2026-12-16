from dataclasses import replace

import allure
import pytest

from utils.api_asserts import assert_contact_matches
from utils.api_data import build_contact, random_phone

pytestmark = pytest.mark.api


@allure.title("Contact lifecycle: create -> read -> update -> delete")
def test_contact_full_lifecycle(api, token, contacts_to_cleanup):
    contact = build_contact()
    contacts_to_cleanup.append(contact.email)  # safeguard: ensure contact is cleaned up even if test fails mid-way

    with allure.step("Create contact"):
        response = api.add_contact(contact, token)
        assert response.status_code == 200, f"got {response.status_code}: {response.text}"

    with allure.step("Read: verify contact exists in list with matching fields"):
        saved = api.find_contact(contact.email, token)
        assert saved is not None, "Contact did not appear in list"
        assert_contact_matches(saved, contact)
        contact.id = saved["id"]

    with allure.step("Update phone and description"):
        updated = replace(contact, phone=random_phone(), description="updated description")
        response = api.update_contact(updated, token)
        assert response.status_code == 200, f"got {response.status_code}: {response.text}"

    with allure.step("Verify changes persisted while other fields remained intact"):
        saved = api.find_contact(contact.email, token)
        assert saved is not None
        assert saved["id"] == contact.id, "Contact id changed after update"
        assert_contact_matches(saved, updated)

    with allure.step("Delete contact"):
        response = api.delete_contact(contact.id, token)
        assert response.status_code == 200, f"got {response.status_code}: {response.text}"

    with allure.step("Verify contact is no longer present"):
        assert api.find_contact(contact.email, token) is None, "Contact still present in list after deletion"
