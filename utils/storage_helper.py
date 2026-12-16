class StorageHelper:
    def __init__(self, driver):
        self.driver = driver

    def set_token(self, token):
        self.driver.execute_script(f"window.localStorage.setItem('token', '{token}');")

# Helper for working with browser localStorage and cookies
# Allows injecting auth token directly into browser localStorage, skipping UI login steps.