import requests

from config import API_URL, DEFAULT_TIMEOUT
from models.contact import Contact
from models.user import User

REGISTRATION_URL = "/v1/user/registration/usernamepassword"
LOGIN_URL = "/v1/user/login/usernamepassword"
CONTACTS_URL = "/v1/contacts"


class ContactApi:
    """Thin wrapper over requests.

    Each method returns a raw Response: assertions belong in tests, not the client.
    *_raw methods accept a plain dict and are useful for negative tests
    where sending a malformed payload not allowed by the model is needed.
    """

    def __init__(self, base_url: str = API_URL):
        self.base_url = (base_url or "").rstrip("/")
        # Quick config check: API_URL should contain only the host, without page path
        assert self.base_url.startswith("http"), f"API_URL is missing or invalid: {base_url!r}"
        assert "swagger" not in self.base_url and "index.html" not in self.base_url, (
            f"API_URL points to Swagger UI instead of host URL: {self.base_url}"
        )

    # ---------- internal ----------
    @staticmethod
    def _auth_headers(token: str | None) -> dict:
        return {"Authorization": f"Bearer {token}"} if token else {}

    def _request(self, method: str, path: str, token: str | None = None, **kwargs):
        return requests.request(
            method,
            f"{self.base_url}{path}",
            headers=self._auth_headers(token),
            timeout=DEFAULT_TIMEOUT,
            **kwargs,
        )

    # ---------- users ----------
    def register_raw(self, payload: dict):
        return self._request("POST", REGISTRATION_URL, json=payload)

    def register(self, user: User):
        # API uses 'username' for this field, while our model calls it 'email'
        return self.register_raw({"username": user.email, "password": user.password})

    def login_raw(self, payload: dict):
        return self._request("POST", LOGIN_URL, json=payload)

    def login(self, user: User):
        return self.login_raw({"username": user.email, "password": user.password})

    # ---------- contacts ----------
    def get_contacts(self, token: str | None = None):
        return self._request("GET", CONTACTS_URL, token)

    def add_contact_raw(self, payload: dict, token: str | None = None):
        return self._request("POST", CONTACTS_URL, token, json=payload)

    def add_contact(self, contact: Contact, token: str | None = None):
        return self.add_contact_raw(contact.to_payload(), token)

    def update_contact_raw(self, payload: dict, token: str | None = None):
        # PUT /v1/contacts: id is passed in the request BODY, not the path
        return self._request("PUT", CONTACTS_URL, token, json=payload)

    def update_contact(self, contact: Contact, token: str | None = None):
        return self.update_contact_raw(contact.to_payload(with_id=True), token)

    def delete_contact(self, contact_id: str, token: str | None = None):
        return self._request("DELETE", f"{CONTACTS_URL}/{contact_id}", token)

    def clear_contacts(self, token: str | None = None):
        """DELETE /v1/contacts/clear: deletes ALL contacts for the token owner."""
        return self._request("DELETE", f"{CONTACTS_URL}/clear", token)

    # ---------- helpers ----------
    def find_contacts(self, email: str, token: str) -> list[dict]:
        """Return ALL contacts matching email (API allows duplicates)."""
        response = self.get_contacts(token)
        assert response.status_code == 200, f"GET /contacts returned {response.status_code}: {response.text}"
        return [item for item in response.json()["contacts"] if item.get("email") == email]

    def find_contact(self, email: str, token: str) -> dict | None:
        """First contact matching email, or None.

        Needed because POST /v1/contacts returns only a message
        ("Contact was added! ID: ..."), not a JSON object with id. Finding it in the list is more reliable.
        """
        found = self.find_contacts(email, token)
        return found[0] if found else None
