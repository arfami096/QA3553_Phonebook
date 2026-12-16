import uuid

from faker import Faker

from models.contact import Contact
from models.user import User

fake = Faker()


def random_phone(length: int = 12) -> str:
    """Digit-only phone number. Per Swagger, 10 to 15 digits are allowed: ^\d{10,15}$"""
    return fake.numerify("#" * length)


def build_contact(**overrides) -> Contact:
    """Valid contact with unique email. Any field can be overridden: build_contact(phone="abc")."""
    data = {
        "name": fake.first_name(),
        "last_name": fake.last_name(),
        "phone": random_phone(),
        "email": f"contact_{uuid.uuid4().hex[:10]}@example.com",
        "address": fake.city(),
        "description": fake.sentence(nb_words=4),
    }
    data.update(overrides)
    return Contact(**data)


def build_user(**overrides) -> User:
    """New user with unique email. Password uses a format accepted by the API."""
    data = {
        "email": f"api_user_{uuid.uuid4().hex[:10]}@example.com",
        "password": "Password123!",
    }
    data.update(overrides)
    return User(**data)