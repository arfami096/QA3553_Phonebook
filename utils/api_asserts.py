from models.contact import Contact


def assert_contact_matches(actual: dict, expected: Contact) -> None:
    """Compare contact returned by API against expected payload field by field.

    Error message immediately shows which field did not match.
    """
    for key, value in expected.to_payload().items():
        assert key in actual, f"Missing field {key} in response"
        assert actual[key] == value, f"Field {key}: expected {value!r}, got {actual[key]!r}"
