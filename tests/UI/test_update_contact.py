import allure
import pytest
from pages.add_page import AddPage
from pages.contacts_page import ContactsPage
from utils.data_generator import DataGenerator


@allure.epic("Phonebook Application")
@allure.feature("Contact Management")
class TestUpdateContact:

    @allure.story("Contact Update Validation")
    @allure.title("Update Name invalid: {invalid_name}")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.xfail(reason="Bug: Update form allows clicking Save on empty name instead of blocking it or showing an alert")
    @pytest.mark.parametrize("invalid_name", ["", "    "])
    def test_update_name_invalid_keeps_save_button_disabled(self, authenticated_driver, invalid_name):
        """T54, T55, T58: Name is required, must not be blank, min 1 symbol."""
        add_page = AddPage(authenticated_driver)
        contacts_page = ContactsPage(authenticated_driver)

        with allure.step("Create test contact"):
            contact = DataGenerator.generate_contact()
            add_page.add_new_contact(contact)

        with allure.step(f"Select contact, open edit form, and enter invalid first name: '{invalid_name}'"):
            contacts_page.select_contact_by_phone(contact.phone)
            contacts_page.click_edit()
            contacts_page.update_name(invalid_name)

        with allure.step("Verify Save button is disabled"):
            assert not contacts_page.is_save_button_enabled(), "Save button should be disabled for empty first name"

    @allure.story("Contact Update Validation")
    @allure.title("Update Name valid: {valid_name}")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("valid_name", ["John123", "Anna-Maria!", "A"])
    def test_update_name_valid(self, authenticated_driver, valid_name):
        """T56, T57: Numbers and special characters are allowed in Name."""
        add_page = AddPage(authenticated_driver)
        contacts_page = ContactsPage(authenticated_driver)

        with allure.step("Create test contact"):
            contact = DataGenerator.generate_contact()
            add_page.add_new_contact(contact)

        with allure.step(f"Select contact, open edit form, and enter valid first name: '{valid_name}'"):
            contacts_page.select_contact_by_phone(contact.phone)
            contacts_page.click_edit()
            contacts_page.update_name(valid_name)

        with allure.step("Verify Save button is enabled and save"):
            assert contacts_page.is_save_button_enabled(), "Save button should be enabled"
            contacts_page.submit_contact()
            contacts_page.select_contact_by_phone(contact.phone)

        with allure.step(f"Wait for update and verify first name '{valid_name}' is present on the card"):
            assert contacts_page.wait_until_card_text_contains(valid_name), \
                f"First name '{valid_name}' was not displayed on the card after saving"
            card_text = contacts_page.get_card_text()
            lines = [line.strip() for line in card_text.splitlines() if line.strip()]
            assert any(valid_name in line for line in lines), \
                f"Expected to find first name '{valid_name}' on card, but got lines: {lines}"

    @allure.story("Contact Update Validation")
    @allure.title("Update Last Name invalid: {invalid_last_name}")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.xfail(reason="Bug: Update form allows clicking Save on empty last name instead of blocking it or showing an alert")
    @pytest.mark.parametrize("invalid_last_name", ["", "    "])
    def test_update_last_name_invalid_keeps_save_button_disabled(self, authenticated_driver, invalid_last_name):
        """T59, T60, T63: Last Name is required, must not be blank, min 1 symbol."""
        add_page = AddPage(authenticated_driver)
        contacts_page = ContactsPage(authenticated_driver)

        with allure.step("Create test contact"):
            contact = DataGenerator.generate_contact()
            add_page.add_new_contact(contact)

        with allure.step(f"Open edit form and enter invalid last name: '{invalid_last_name}'"):
            contacts_page.select_contact_by_phone(contact.phone)
            contacts_page.click_edit()
            contacts_page.update_last_name(invalid_last_name)

        with allure.step("Verify Save button is disabled"):
            assert not contacts_page.is_save_button_enabled(), "Save button should be disabled for empty last name"

    @allure.story("Contact Update Validation")
    @allure.title("Update Last Name valid: {valid_last_name}")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("valid_last_name", ["Smith99", "O'Connor#", "B"])
    def test_update_last_name_valid(self, authenticated_driver, valid_last_name):
        """T61, T62: Numbers and special characters allowed in Last Name."""
        add_page = AddPage(authenticated_driver)
        contacts_page = ContactsPage(authenticated_driver)

        with allure.step("Create test contact"):
            contact = DataGenerator.generate_contact()
            add_page.add_new_contact(contact)

        with allure.step(f"Open edit form and enter valid last name: '{valid_last_name}'"):
            contacts_page.select_contact_by_phone(contact.phone)
            contacts_page.click_edit()
            contacts_page.update_last_name(valid_last_name)

        with allure.step("Verify Save button is enabled and save"):
            assert contacts_page.is_save_button_enabled(), "Save button should be enabled"
            contacts_page.submit_contact()
            contacts_page.select_contact_by_phone(contact.phone)

        with allure.step(f"Wait for update and verify last name '{valid_last_name}' is present on the card"):
            assert contacts_page.wait_until_card_text_contains(valid_last_name), \
                f"Last name '{valid_last_name}' was not displayed on the card after saving"
            card_text = contacts_page.get_card_text()
            lines = [line.strip() for line in card_text.splitlines() if line.strip()]
            assert any(valid_last_name in line for line in lines), \
                f"Expected to find last name '{valid_last_name}' on card, but got lines: {lines}"

    @allure.story("Contact Update Validation")
    @allure.title("Update Email invalid: {invalid_email}")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.xfail(reason="Bug: Application allows saving contact with empty or invalid email during update")
    @pytest.mark.parametrize("invalid_email", [
        "", "testmail.com", "test@@mail.com", "@mail.com", "test@", "тест@mail.com"
    ])
    def test_update_email_invalid_keeps_save_button_disabled(self, authenticated_driver, invalid_email):
        """T64-T69: Email format validation."""
        add_page = AddPage(authenticated_driver)
        contacts_page = ContactsPage(authenticated_driver)

        with allure.step("Create test contact"):
            contact = DataGenerator.generate_contact()
            add_page.add_new_contact(contact)

        with allure.step(f"Open edit form and enter invalid email: '{invalid_email}'"):
            contacts_page.select_contact_by_phone(contact.phone)
            contacts_page.click_edit()
            contacts_page.update_email(invalid_email)

        with allure.step("Verify Save button is disabled"):
            assert not contacts_page.is_save_button_enabled(), "Save button should be disabled for invalid email"

    @allure.story("Contact Update Validation")
    @allure.title("Update Email valid: {valid_email}")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("valid_email", ["new_mail@gmail.com", "user.name@domain.co", "test+tag@mail.org"])
    def test_update_email_valid(self, authenticated_driver, valid_email):
        """Positive test for valid email addresses."""
        add_page = AddPage(authenticated_driver)
        contacts_page = ContactsPage(authenticated_driver)

        with allure.step("Create test contact"):
            contact = DataGenerator.generate_contact()
            add_page.add_new_contact(contact)

        with allure.step(f"Open edit form and enter valid email: '{valid_email}'"):
            contacts_page.select_contact_by_phone(contact.phone)
            contacts_page.click_edit()
            contacts_page.update_email(valid_email)

        with allure.step("Verify Save button is enabled and save"):
            assert contacts_page.is_save_button_enabled(), "Save button should be enabled"
            contacts_page.submit_contact()
            contacts_page.select_contact_by_phone(contact.phone)

        with allure.step(f"Wait for update and verify email '{valid_email}' is present on the card"):
            assert contacts_page.wait_until_card_text_contains(valid_email), \
                f"Email '{valid_email}' was not displayed on the card after saving"
            card_text = contacts_page.get_card_text()
            lines = [line.strip() for line in card_text.splitlines() if line.strip()]
            assert any(valid_email in line for line in lines), \
                f"Expected to find email '{valid_email}' on card, but got lines: {lines}"

    @allure.story("Contact Update Validation")
    @allure.title("Update Email duplicate check")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.xfail(reason="Bug: Update form allows saving duplicate emails (T70)")
    def test_update_email_duplicate(self, authenticated_driver):
        """T70: Email should not be repeated with existing contact."""
        add_page = AddPage(authenticated_driver)
        contacts_page = ContactsPage(authenticated_driver)

        with allure.step("Create test contact"):
            contact = DataGenerator.generate_contact()
            add_page.add_new_contact(contact)

        existing_email = "already_exists@mail.com"

        with allure.step(f"Attempt to update email to existing duplicate: '{existing_email}'"):
            contacts_page.select_contact_by_phone(contact.phone)
            contacts_page.click_edit()
            contacts_page.update_email(existing_email)
            contacts_page.submit_contact()

        with allure.step("Verify error/alert handling"):
            assert contacts_page.handle_error_or_alert(), "System should have rejected duplicate email!"

    @allure.story("Contact Update Validation")
    @allure.title("Update Address invalid: {invalid_address}")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.xfail(reason="Bug: Update form allows clicking Save on empty address instead of blocking it")
    @pytest.mark.parametrize("invalid_address", ["", "    "])
    def test_update_address_invalid_keeps_save_button_disabled(self, authenticated_driver, invalid_address):
        """T71, T72, T75: Address is required, must not be blank."""
        add_page = AddPage(authenticated_driver)
        contacts_page = ContactsPage(authenticated_driver)

        with allure.step("Create test contact"):
            contact = DataGenerator.generate_contact()
            add_page.add_new_contact(contact)

        with allure.step(f"Open edit form and enter invalid address: '{invalid_address}'"):
            contacts_page.select_contact_by_phone(contact.phone)
            contacts_page.click_edit()
            contacts_page.update_address(invalid_address)

        with allure.step("Verify Save button is disabled"):
            assert not contacts_page.is_save_button_enabled(), "Save button should be disabled for empty address"

    @allure.story("Contact Update Validation")
    @allure.title("Update Address valid: {valid_address}")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("valid_address", ["Main St 12", "Street #5/B", "X"])
    def test_update_address_valid(self, authenticated_driver, valid_address):
        """T73, T74: Numbers and special characters allowed in Address."""
        add_page = AddPage(authenticated_driver)
        contacts_page = ContactsPage(authenticated_driver)

        clean_address = " ".join(valid_address.splitlines()).strip()

        with allure.step("Create test contact"):
            contact = DataGenerator.generate_contact()
            add_page.add_new_contact(contact)

        with allure.step(f"Open edit form and enter valid address: '{clean_address}'"):
            contacts_page.select_contact_by_phone(contact.phone)
            contacts_page.click_edit()
            contacts_page.update_address(clean_address)

        with allure.step("Verify Save button is enabled and save"):
            assert contacts_page.is_save_button_enabled(), "Save button should be enabled"
            contacts_page.submit_contact()
            contacts_page.select_contact_by_phone(contact.phone)

        with allure.step(f"Wait for update and verify address '{clean_address}' is present on the card"):
            assert contacts_page.wait_until_card_text_contains(clean_address), \
                f"Address '{clean_address}' was not displayed on the card after saving"
            card_text = contacts_page.get_card_text()
            lines = [line.strip() for line in card_text.splitlines() if line.strip()]
            assert any(clean_address in line for line in lines), \
                f"Expected to find address '{clean_address}' on card, but got lines: {lines}"

    @allure.story("Contact Update Validation")
    @allure.title("Update Phone invalid: {invalid_phone}")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.xfail(reason="Bug: Update form allows clicking Save on invalid phone instead of blocking it")
    @pytest.mark.parametrize("invalid_phone", [
        "", "123456789", "1234567890123456", "12345-67890", "12345abc901"
    ])
    def test_update_phone_invalid_keeps_save_button_disabled(self, authenticated_driver, invalid_phone):
        """T76-T82: Phone number validation (digits only, length 10-15)."""
        add_page = AddPage(authenticated_driver)
        contacts_page = ContactsPage(authenticated_driver)

        with allure.step("Create test contact"):
            contact = DataGenerator.generate_contact()
            add_page.add_new_contact(contact)

        with allure.step(f"Open edit form and enter invalid phone: '{invalid_phone}'"):
            contacts_page.select_contact_by_phone(contact.phone)
            contacts_page.click_edit()
            contacts_page.update_phone(invalid_phone)

        with allure.step("Verify Save button is disabled"):
            assert not contacts_page.is_save_button_enabled()

    @allure.story("Contact Update Validation")
    @allure.title("Update Phone valid: {valid_phone}")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("valid_phone", ["9998887766", "123456789012"])
    def test_update_phone_valid(self, authenticated_driver, valid_phone):
        """Positive test for valid phone numbers."""
        add_page = AddPage(authenticated_driver)
        contacts_page = ContactsPage(authenticated_driver)

        with allure.step("Create test contact"):
            contact = DataGenerator.generate_contact()
            add_page.add_new_contact(contact)

        with allure.step(f"Open edit form and enter new valid phone: '{valid_phone}'"):
            contacts_page.select_contact_by_phone(contact.phone)
            contacts_page.click_edit()
            contacts_page.update_phone(valid_phone)

        with allure.step("Save changes"):
            assert contacts_page.is_save_button_enabled(), "Save button should be enabled"
            contacts_page.submit_contact()
            contacts_page.select_contact_by_phone(valid_phone)

        with allure.step(f"Wait for update and verify phone '{valid_phone}' is present on the card"):
            assert contacts_page.wait_until_card_text_contains(valid_phone), \
                f"Phone '{valid_phone}' was not displayed on the card after saving"
            card_text = contacts_page.get_card_text()
            lines = [line.strip() for line in card_text.splitlines() if line.strip()]
            assert any(valid_phone in line for line in lines), \
                f"Expected to find phone '{valid_phone}' on card, but got lines: {lines}"

    @allure.story("Contact Update Validation")
    @allure.title("Update Phone duplicate check")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.xfail(reason="Bug: Application allows updating phone to a duplicate of an existing contact")
    def test_update_phone_duplicate(self, authenticated_driver):
        """T83: Phone should not repeat an existing contact's phone."""
        add_page = AddPage(authenticated_driver)
        contacts_page = ContactsPage(authenticated_driver)

        with allure.step("Create test contact"):
            contact = DataGenerator.generate_contact()
            add_page.add_new_contact(contact)

        existing_phone = "0530000000"

        with allure.step(f"Attempt to update phone to duplicate: '{existing_phone}'"):
            contacts_page.select_contact_by_phone(contact.phone)
            contacts_page.click_edit()
            contacts_page.update_phone(existing_phone)
            contacts_page.submit_contact()

        with allure.step("Verify system rejected duplicate phone"):
            assert contacts_page.handle_error_or_alert(), "System should have rejected duplicate phone!"

    @allure.story("Contact Update Validation")
    @allure.title("Validation for Description: '{valid_description}'")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.parametrize("valid_description", [
        "",  # Clear description / empty description (optional field)
        pytest.param("Description 123", marks=pytest.mark.xfail(
            reason="Bug: Description with numbers is not displayed in contact card after update")),
        pytest.param("Notes #!@", marks=pytest.mark.xfail(
            reason="Bug: Description with symbols is not displayed in contact card after update"))
    ])
    def test_update_description_valid(self, authenticated_driver, valid_description):
        """T84-T86: Description is not required, supports numbers and special characters."""
        add_page = AddPage(authenticated_driver)
        contacts_page = ContactsPage(authenticated_driver)

        with allure.step("Create test contact"):
            contact = DataGenerator.generate_contact()
            add_page.add_new_contact(contact)

        with allure.step(f"Open edit form and enter description: '{valid_description}'"):
            contacts_page.select_contact_by_phone(contact.phone)
            contacts_page.click_edit()
            contacts_page.update_description(valid_description)

        with allure.step("Verify Save button is enabled and save"):
            assert contacts_page.is_save_button_enabled(), "Save button should be enabled"
            contacts_page.submit_contact()

        # 1. If empty string passed (cleared description / left empty)
        if not valid_description.strip():
            with allure.step("Verify form saved without errors for empty description"):
                # Since description is optional, save succeeds and active contact stays selected
                assert not contacts_page.is_save_button_enabled(), "After successful save, form should close or disable Save button"

        # 2. If text was passed — verify it appears on the card
        else:
            with allure.step(
                    f"Wait for update and verify description '{valid_description}' is present on the card"):
                assert contacts_page.wait_until_card_text_contains(valid_description), \
                    f"Description '{valid_description}' was not displayed on the card after saving"