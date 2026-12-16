import allure
import pytest
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait

from pages.add_page import AddPage
from utils.data_generator import DataGenerator
from utils.logger import get_logger

logger = get_logger(__name__)


def _is_rejected_on_form(driver, timeout: float = 2.0) -> bool:
  if "/add" in driver.current_url:
    return True
  try:
    WebDriverWait(driver, timeout).until(EC.alert_is_present())
    return True
  except Exception:
    return False


@allure.epic("Phonebook Application")
@allure.feature("Contact Management")
class TestAddContact:

  @allure.story("Successful Contact Creation")
  @allure.title("Add contact with valid generated data")
  @allure.severity(allure.severity_level.BLOCKER)
  def test_add_contact_positive(self, authenticated_driver):
    logger.info("Starting test: successful contact creation with valid data")
    add_page = AddPage(authenticated_driver)
    contact = DataGenerator.generate_contact()
    logger.info(
        f"Generated test contact: {contact.name} {contact.last_name} |"
        f" {contact.phone}"
    )

    with allure.step("Fill and submit the new contact form"):
      logger.info("Fill out the new contact form and submit")
      add_page.add_new_contact(contact)

    with allure.step("Verify user is redirected to the contacts list"):
      logger.info(
          "Verify user is redirected to the contacts list page (/contacts)"
      )
      WebDriverWait(authenticated_driver, 5).until(
          EC.url_contains("/contacts")
      )
      assert "contacts" in authenticated_driver.current_url
      logger.info("Test passed: redirect confirmed")

  @allure.story("Optional Fields Handling")
  @allure.title("Add contact with empty description field")
  @allure.severity(allure.severity_level.NORMAL)
  def test_add_contact_with_empty_description(self, authenticated_driver):
    logger.info("Starting test: creating a contact with an empty description")
    add_page = AddPage(authenticated_driver)
    contact = DataGenerator.generate_contact(description="")

    with allure.step("Create contact with empty description"):
      logger.info("Fill out form with empty description and submit")
      add_page.add_new_contact(contact)

    with allure.step("Verify successful redirection to contacts list"):
      logger.info("Verify successful redirect to contacts list")
      WebDriverWait(authenticated_driver, 5).until(
          EC.url_contains("/contacts")
      )
      assert "contacts" in authenticated_driver.current_url
      logger.info("Test passed")

  @allure.story("Optional Fields Handling")
  @allure.title("Add contact with numbers and symbols in description")
  @allure.severity(allure.severity_level.NORMAL)
  def test_add_contact_description_with_numbers_and_symbols(
      self, authenticated_driver
  ):
    logger.info(
        "Starting test: creating a contact with digits and special characters in description"
    )
    add_page = AddPage(authenticated_driver)
    contact = DataGenerator.generate_contact(
        description="Test description! 123 #@$"
    )

    with allure.step("Create contact with complex symbols in description"):
      logger.info("Fill out form and submit contact")
      add_page.add_new_contact(contact)

    with allure.step("Verify successful redirection to contacts list"):
      logger.info("Verify successful redirect to contacts list")
      WebDriverWait(authenticated_driver, 5).until(
          EC.url_contains("/contacts")
      )
      assert "contacts" in authenticated_driver.current_url
      logger.info("Test passed")

  @allure.story("Form Validation")
  @allure.title("Attempt to submit completely empty contact form")
  @allure.severity(allure.severity_level.CRITICAL)
  def test_add_contact_all_fields_empty(self, authenticated_driver):
    logger.info("Starting negative test: submitting a completely empty form")
    add_page = AddPage(authenticated_driver)

    with allure.step("Open contact form and submit without filling fields"):
      logger.info("Open form and attempt to submit without filling fields")
      add_page.open_contact_form()
      try:
        add_page.submit_contact()
      except Exception as e:
        logger.info(f"Caught expected exception/action on submit: {e}")

    with allure.step("Verify that user remains on the add contact page"):
      logger.info("Verify user remains on /add page")
      assert "/add" in authenticated_driver.current_url, (
          "Error: completely empty form was allowed to submit!"
      )
      logger.info("Test passed: form submission blocked")

  @allure.story("Field Validation")
  @allure.title(
      "Test text fields with valid variations: {field_name} -> {valid_value}"
  )
  @allure.severity(allure.severity_level.NORMAL)
  @pytest.mark.parametrize(
      "field_name, valid_value",
      [
          ("name", "A"),
          ("name", "John2"),
          ("name", "O'Connor"),
          ("last_name", "B"),
          ("last_name", "Smith-Jr"),
          ("last_name", "Agent007"),
          ("address", "X"),
          ("address", "Apt 4B"),
          ("address", "St. John's, #5"),
      ],
  )
  def test_contact_text_fields_valid_variations(
      self, authenticated_driver, field_name, valid_value
  ):
    logger.info(
        f"Starting parametrized test: validating valid value"
        f" '{valid_value}' for field '{field_name}'"
    )
    add_page = AddPage(authenticated_driver)
    overrides = {field_name: valid_value}
    contact = DataGenerator.generate_contact(**overrides)

    with allure.step(f"Add contact with valid {field_name}: '{valid_value}'"):
      logger.info(f"Adding contact with {field_name} = {valid_value}")
      add_page.add_new_contact(contact)

    with allure.step("Verify successful creation and redirect"):
      logger.info("Verify successful creation and redirect")
      WebDriverWait(authenticated_driver, 5).until(
          EC.url_contains("/contacts")
      )
      assert "contacts" in authenticated_driver.current_url, (
          f"Error: field '{field_name}' rejected a valid value"
          f" '{valid_value}'!"
      )
      logger.info("Value validation passed")

  @allure.story("Field Validation")
  @allure.title(
      "Negative validation for {field_name} with value '{invalid_value}'"
  )
  @pytest.mark.parametrize(
      "field_name, invalid_value, expected_behavior, expected_alert",
      [
          pytest.param("name", "", "stay_on_page", None),
          pytest.param("last_name", "", "stay_on_page", None),
          pytest.param("phone", "", "stay_on_page", None),
          pytest.param("email", "", "stay_on_page", None),
          pytest.param("address", "", "stay_on_page", None),
          pytest.param(
              "email", "userexample.com", "alert", AddPage.EMAIL_ALERT_TEXT
          ),
          pytest.param(
              "email", "user@@example.com", "alert", AddPage.EMAIL_ALERT_TEXT
          ),
          pytest.param(
              "email", "@domain.com", "alert", AddPage.EMAIL_ALERT_TEXT
          ),
          pytest.param("email", "user@", "alert", AddPage.EMAIL_ALERT_TEXT),
          pytest.param(
              "email",
              "user@domain.com",
              "alert",
              AddPage.EMAIL_ALERT_TEXT,
              marks=pytest.mark.xfail(
                  reason=(
                      "Bug: Application accepts Cyrillic characters in email"
                      " field"
                  )
              ),
          ),
          pytest.param("phone", "abc_phone", "alert", AddPage.PHONE_ALERT_TEXT),
          pytest.param("phone", "12345", "alert", AddPage.PHONE_ALERT_TEXT),
          pytest.param(
              "phone", "1234567890123456", "alert", AddPage.PHONE_ALERT_TEXT
          ),
          pytest.param("phone", "12345-67890", "alert", AddPage.PHONE_ALERT_TEXT),
      ],
  )
  def test_add_contact_negative_validation(
      self,
      authenticated_driver,
      field_name,
      invalid_value,
      expected_behavior,
      expected_alert,
  ):
    allure.dynamic.severity(allure.severity_level.CRITICAL)
    logger.info(
        f"Starting negative test: field '{field_name}' with value"
        f" '{invalid_value}' (expected: {expected_behavior})"
    )

    add_contact_page = AddPage(authenticated_driver)
    overrides = {field_name: invalid_value}
    contact = DataGenerator.generate_contact(**overrides)

    with allure.step(
        f"Fill form with invalid data into {field_name}: '{invalid_value}'"
    ):
      add_contact_page.open_contact_form()
      add_contact_page.fill_contact_form(contact)
      try:
        add_contact_page.submit_contact()
      except Exception as e:
        logger.info(f"Submit action raised an exception: {e}")

    if expected_behavior == "stay_on_page":
      with allure.step("Verify that form blocks submission and stays on /add"):
        logger.info("Verify form is blocked and remained on /add")
        assert "/add" in authenticated_driver.current_url, (
            f"Error: when field '{field_name}' was empty, form submitted even though"
            " it should have remained on /add!"
        )

    elif expected_behavior == "alert":
      with allure.step(
          f"Verify warning alert appears with text containing '{expected_alert}'"
      ):
        logger.info("Waiting for browser error alert")
        wait = WebDriverWait(authenticated_driver, 5)
        alert = wait.until(EC.alert_is_present())
        alert_text = alert.text
        logger.info(f"Captured alert text: '{alert_text}'")
        alert.accept()

        assert expected_alert in alert_text, (
            f"Expected alert with text '{expected_alert}', but got:"
            f" '{alert_text}'"
        )
    logger.info("Negative test passed")

  @allure.story("Duplicate Control")
  @allure.title("Prevent creating contact with duplicate email")
  @allure.severity(allure.severity_level.CRITICAL)
  def test_add_contact_duplicate_email(self, authenticated_driver):
    logger.info("Starting test: verifying duplicate email is blocked")
    add_page = AddPage(authenticated_driver)
    contact = DataGenerator.generate_contact()

    with allure.step("Create the initial contact"):
      logger.info(f"Creating base contact with email: {contact.email}")
      add_page.add_new_contact(contact)
      WebDriverWait(authenticated_driver, 5).until(EC.url_contains("/contacts"))

    with allure.step("Attempt to create another contact with the same email"):
      logger.info("Attempting to create a second contact with the same email")
      add_page.open_contact_form()
      duplicate_contact = DataGenerator.generate_contact(email=contact.email)
      add_page.fill_contact_form(duplicate_contact)
      try:
        add_page.submit_contact()
      except Exception as e:
        logger.info(f"Duplicate submit raised an exception: {e}")

    with allure.step("Verify system rejects duplicate email"):
      logger.info("Verify system blocked the duplicate")
      assert _is_rejected_on_form(authenticated_driver), (
          "Error: application allowed creating a second contact with an already"
          " existing email!"
      )
      logger.info("Duplicate email test passed")

  @allure.story("Duplicate Control")
  @allure.title("Prevent creating contact with duplicate phone number")
  @allure.severity(allure.severity_level.CRITICAL)
  def test_add_contact_duplicate_phone(self, authenticated_driver):
    logger.info("Starting test: verifying duplicate phone number is blocked")
    add_page = AddPage(authenticated_driver)
    first_contact = DataGenerator.generate_contact()

    with allure.step("Create the initial contact"):
      logger.info(f"Creating base contact with phone: {first_contact.phone}")
      add_page.add_new_contact(first_contact)
      WebDriverWait(authenticated_driver, 5).until(EC.url_contains("/contacts"))

    with allure.step(
        "Attempt to create another contact with the same phone number"
    ):
      logger.info("Attempting to create a second contact with the same phone number")
      add_page.open_contact_form()
      duplicate_contact = DataGenerator.generate_contact(
          phone=first_contact.phone
      )
      add_page.fill_contact_form(duplicate_contact)
      try:
        add_page.submit_contact()
      except Exception as e:
        logger.info(f"Duplicate phone submit raised an exception: {e}")

    with allure.step("Verify system rejects duplicate phone number"):
      logger.info("Verify system rejected duplicate phone creation")
      assert _is_rejected_on_form(authenticated_driver), (
          "Error: application allowed creating a second contact with an already"
          " existing phone number!"
      )
      logger.info("Duplicate phone test passed")