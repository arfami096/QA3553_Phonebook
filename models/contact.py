from dataclasses import dataclass


@dataclass
class Contact:
    name: str
    last_name: str
    phone: str
    email: str
    address: str
    description: str
    id: str | None = None

    def to_payload(self, with_id: bool = False) -> dict:
        payload = {
            "name": self.name,
            "lastName": self.last_name,
            "phone": self.phone,
            "email": self.email,
            "address": self.address,
            "description": self.description,
        }
        if with_id and self.id is not None:
            payload["id"] = self.id
        return payload
