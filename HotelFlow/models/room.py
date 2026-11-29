"""Room data model and validation rules for HotelFlow."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Any, Mapping

ROOM_TYPES: tuple[str, ...] = ("Single", "Double", "Suite")
ROOM_STATUSES: tuple[str, ...] = ("Available", "Occupied", "Maintenance")


def _is_valid_int(value: Any) -> bool:
    """Return True if value is a true integer (excluding booleans)."""
    return isinstance(value, int) and not isinstance(value, bool)


@dataclass
class Room:
    """Represents a hotel room record and enforces room validation rules."""

    room_number: str
    room_type: str
    capacity: int
    price_per_night: float
    status: str = "Available"
    id: int | None = None
    created_at: str | None = None

    def __post_init__(self) -> None:
        self.validate()

    def validate(self) -> None:
        """Validate room fields and normalize string and numeric values."""
        if not isinstance(self.room_number, str) or not self.room_number.strip():
            raise ValueError("Room number is required.")
        self.room_number = self.room_number.strip()

        if self.room_type not in ROOM_TYPES:
            allowed = ", ".join(ROOM_TYPES)
            raise ValueError(f"Room type must be one of: {allowed}.")

        if not _is_valid_int(self.capacity) or self.capacity <= 0:
            raise ValueError("Room capacity must be a positive whole number.")

        if isinstance(self.price_per_night, bool) or not isinstance(
            self.price_per_night, (int, float)
        ):
            raise ValueError("Price per night must be a valid number.")
        price = float(self.price_per_night)
        if not math.isfinite(price) or price < 0:
            raise ValueError("Price per night cannot be negative.")
        self.price_per_night = round(price, 2)

        if self.status not in ROOM_STATUSES:
            allowed = ", ".join(ROOM_STATUSES)
            raise ValueError(f"Room status must be one of: {allowed}.")

        if self.id is not None and (not _is_valid_int(self.id) or self.id <= 0):
            raise ValueError("Room ID must be a positive integer.")

    @classmethod
    def from_row(cls, row: Mapping[str, Any]) -> Room:
        """Construct a validated Room instance from a SQLite row mapping."""
        return cls(
            id=row["id"],
            room_number=row["room_number"],
            room_type=row["room_type"],
            capacity=row["capacity"],
            price_per_night=row["price_per_night"],
            status=row["status"],
            created_at=row["created_at"],
        )
