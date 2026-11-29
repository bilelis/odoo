"""Guest data model and validation rules for HotelFlow."""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Any, Mapping

_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_PHONE_PATTERN = re.compile(r"^[0-9+\-\s().]{3,30}$")


def _clean_optional_text(value: str | None) -> str | None:
    """Normalize optional text fields so empty strings become None."""
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError("Optional text fields must be strings.")
    stripped = value.strip()
    return stripped if stripped else None


@dataclass
class Guest:
    """Represents a hotel guest record and enforces guest validation rules."""

    full_name: str
    email: str | None = None
    phone: str | None = None
    identity_number: str | None = None
    id: int | None = None
    created_at: str | None = None

    def __post_init__(self) -> None:
        self.validate()

    def validate(self) -> None:
        """Validate guest fields and normalize optional strings."""
        if not isinstance(self.full_name, str) or not self.full_name.strip():
            raise ValueError("Guest full name is required.")
        self.full_name = self.full_name.strip()

        self.email = _clean_optional_text(self.email)
        if self.email is not None and not _EMAIL_PATTERN.fullmatch(self.email):
            raise ValueError("Email address format is invalid.")

        self.phone = _clean_optional_text(self.phone)
        if self.phone is not None:
            if not _PHONE_PATTERN.fullmatch(self.phone) or not any(
                ch.isdigit() for ch in self.phone
            ):
                raise ValueError("Phone number format is invalid.")

        self.identity_number = _clean_optional_text(self.identity_number)

        if self.id is not None and (
            isinstance(self.id, bool) or not isinstance(self.id, int) or self.id <= 0
        ):
            raise ValueError("Guest ID must be a positive integer.")

    @classmethod
    def from_row(cls, row: Mapping[str, Any]) -> Guest:
        """Construct a validated Guest instance from a SQLite row mapping."""
        return cls(
            id=row["id"],
            full_name=row["full_name"],
            email=row["email"],
            phone=row["phone"],
            identity_number=row["identity_number"],
            created_at=row["created_at"],
        )
