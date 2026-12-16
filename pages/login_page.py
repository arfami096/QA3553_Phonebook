from selenium.common import TimeoutException, NoAlertPresentException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait

from pages.base_page import BasePage


class LoginPage(BasePage):
    LOGIN_NAV_LINK = (By.CSS_SELECTOR, "[href='/login']")
    EMAIL_INPUT = (By.CSS_SELECTOR, "[name='email']")
    PASSWORD_INPUT = (By.CSS_SELECTOR, "[name='password']")
    LOGIN_BTN = (By.XPATH, "//button[text()='Login']")
    REGISTRATION_BTN = (By.XPATH, "//button[text()='Registration']")
    SIGN_OUT_BTN = (By.XPATH, "//*[text()='Sign Out']")
    ERROR_MESSAGE = (By.XPATH, "//div[text()='Login Failed with code 401']")

    BASE_URL = "https://telranedu.web.app/"

    def open_login_form(self):
        self.driver.get(self.BASE_URL)
        # Click directly; if element is missing, test fails with TimeoutException
        self.click(self.LOGIN_NAV_LINK)


    def fill_email(self, email: str):
        self.fill(self.EMAIL_INPUT, email)

    def fill_password(self, password: str):
        self.fill(self.PASSWORD_INPUT, password)

    def fill_login_form(self, email: str, password: str):
        # Print with flush=True so pytest does not buffer output
        print(
            f"\n[UI DEBUG] Email: {email} | Password: {password}", flush=True
        )
        self.fill(self.EMAIL_INPUT, email)
        self.fill(self.PASSWORD_INPUT, password)

    def submit_login(self):
        self.click(self.LOGIN_BTN)

    def login(self, email, password):
        """Helper method to log in a user"""
        self.open_login_form()
        self.fill_login_form(email, password)
        self.submit_login()

    def submit_registration(self):
        self.click(self.REGISTRATION_BTN)

    def is_logged(self) -> bool:
        try:
            # Wait up to 10 seconds for Sign Out button to appear
            WebDriverWait(self.driver, 10).until(
                EC.visibility_of_element_located(self.SIGN_OUT_BTN)
            )
            return True
        except TimeoutException:
            return False

    def get_error_message(self, timeout=3) -> str:
        """
        General helper: checks for a system alert,
        or searches for an error element in the page DOM.
        """
        # 1. First check whether a system alert appeared
        try:
            alert = WebDriverWait(self.driver, 3).until(EC.alert_is_present())
            alert_text = alert.text
            alert.accept()  # Dismiss alert immediately so it does not block the page

            return alert_text
        except (TimeoutException, NoAlertPresentException):
            pass

        # 2. If no alert is present, look for error element in DOM using self.ERROR_MESSAGE
        try:
            error_element = WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located(self.ERROR_MESSAGE)
            )
            return error_element.text

        except TimeoutException:
            pass

        # 3. Fallback: check whether error text is stored in value or innerHTML if applicable
        try:
            element = self.driver.find_element(*self.ERROR_MESSAGE)
            text = element.text or element.get_attribute("value") or element.get_attribute("innerText")

            if text:
                return text
        except Exception:
            pass

        raise AssertionError(
            "No error found: neither system alert nor DOM error element (self.ERROR_MESSAGE) detected!")

    def get_alert_text(self) -> str:
        alert = self.wait.until(EC.alert_is_present())
        return alert.text

    def accept_alert(self):
        self.driver.switch_to.alert.accept()

    def logout(self):
        self.click(self.SIGN_OUT_BTN)