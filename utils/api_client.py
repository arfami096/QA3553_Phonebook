from config import API_URL
import requests


class ApiClient:

  def __init__(self, base_url=API_URL):
    self.base_url = base_url
    self.session = requests.Session()
    self.session.headers.update({
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Origin": "https://telranedu.web.app",
        "Referer": "https://telranedu.web.app/",
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
            " (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        ),
    })

  def register_user(self, email, password):
      """Quick user registration via API"""
      url = f"{self.base_url}/v1/user/registration/usernamepassword"
      payload = {"username": email, "password": password}

      # Keep using self.session to preserve cookies and session context
      response = self.session.post(url, json=payload)
      return response

  def login_user(self, email, password):
    """User login via API to obtain token"""
    url = f"{self.base_url}/v1/user/login/usernamepassword"
    payload = {"username": email, "password": password}
    response = self.session.post(url, json=payload)

    if response.status_code == 200:
      return response.json().get("token")
    return None