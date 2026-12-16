""""Base Person class demonstrating inheritance"""

import re

class Person:
    """Base class representing a person with a name and an email."""
    _id_counter = 0 # Class attribute for ID generation
    def __init__(self, name: str, email: str = "") -> None | Exception:
        """Initialize a Person object with a name and an optional email."""
        if not name or not name.strip():
            raise ValueError("Name cannot be empty")
        Person._id_counter += 1
        self._id = Person._id_counter
        self._name = name.strip()
        self._email = ""
        self.email = email or ""

    # Properties (encapsulation)
    @property
    def id(self) -> int:
        return self._id

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None | Exception:
        if not value or not value.strip():
            raise ValueError("Name cannot be empty")
        self._name = value.strip()

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str) -> None | Exception:
        value = (value or "").strip()
        if value and not re.match(
            r"^[a-z0-9!#$%&'*+/=?^_`{|}~-]+(?:\.[a-z0-9!#$%&'*+/=?^_`{|}~-]+)*@"
            r"(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+"
            r"[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$",
            value,
            re.IGNORECASE,
        ):
            raise ValueError("Invalid email address")
        self._email = value

    # Dunder Methods (double score methods or magic methods)
    def __str__(self) -> str: # User-friendly
        return f"{self._name} <{self._email}>" if self._email else self._name

    def __repr__(self) -> str: # Developer-friendly
        return f"Person(id={self._id}, name={self._name!r}, email={self._email!r})"

    def to_dict(self) -> dict:
        return {
            "id": self._id,
            "name" : self._name,
            "email": self._email
        }
    @classmethod
    def from_dict(cls, data: dict) -> "Person":
        obj = cls(data.get("name", ""), data.get("email", ""))
        obj._id = data.get("id", obj._id)
        return obj