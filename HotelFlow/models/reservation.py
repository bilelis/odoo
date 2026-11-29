"""Reservation data model, date helpers, and validation rules for HotelFlow."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
import math
import re
import secrets
from typing import Any, Mapping

RESERVATION_STATUSES: tuple[str, ...] = (
    "Pending",
    "Confirmed",
    "Checked In",
    "Completed",
    "Cancelled",
)
BLOCKING_RESERVATION_STATUSES: tuple[str, ...] = (
    "Pending",
    "Confirmed",
    "Checked In",
)
DATE_FORMAT = "%Y-%m-%d"
_ISO_DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _is_valid_int(value: Any) -> bool:
    """Return True if value is a true integer (excluding booleans)."""
    return isinstance(value, int) and not isinstance(value, bool)


def parse_iso_date(value: str, field_name: str = "Date") -> date:
    """Parse a strict YYYY-MM-DD date string into a datetime.date object."""
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a YYYY-MM-DD date string.")
    cleaned = value.strip()
    if not _ISO_DATE_PATTERN.fullmatch(cleaned):
        raise ValueError(f"{field_name} must follow the YYYY-MM-DD format.")
    try:
        return datetime.strptime(cleaned, DATE_FORMAT).date()
    except ValueError as exc:
        raise ValueError(f"{field_name} is not a valid calendar date.") from exc


def calculate_nights(check_in_date: str, check_out_date: str) -> int:
    """Validate stay dates and calculate the positive number of nights."""
    check_in = parse_iso_date(check_in_date, "Check-in date")
    check_out = parse_iso_date(check_out_date, "Check-out date")
    nights = (check_out - check_in).days
    if nights <= 0:
        raise ValueError("Check-out date must be later than check-in date.")
    return nights


def calculate_total_price(total_nights: int, price_per_night: float) -> float:
    """Calculate total reservation price rounded to two decimal places."""
    return round(int(total_nights) * float(price_per_night), 2)


def generate_reservation_reference(prefix_date: str | None = None) -> str:
    """Generate a unique human-readable reservation reference."""
    date_part = (
        prefix_date.replace("-", "")
        if prefix_date and _ISO_DATE_PATTERN.fullmatch(prefix_date)
        else date.today().strftime("%Y%m%d")
    )
    random_part = secrets.token_hex(3).upper()
    return f"HF-{date_part}-{random_part}"


@dataclass
class Reservation:
    """Represents a hotel reservation and enforces core booking invariants."""

    guest_id: int
    room_id: int
    check_in_date: str
    check_out_date: str
    number_of_guests: int
    price_per_night: float
    reservation_reference: str = ""
    total_nights: int | None = None
    total_price: float | None = None
    status: str = "Pending"
    id: int | None = None
    created_at: str | None = None

    def __post_init__(self) -> None:
        self.validate()

    def validate(self) -> None:
        """Validate reservation fields, dates, and calculated pricing consistency."""
        if not _is_valid_int(self.guest_id) or self.guest_id <= 0:
            raise ValueError("A valid guest must be selected.")

        if not _is_valid_int(self.room_id) or self.room_id <= 0:
            raise ValueError("A valid room must be selected.")

        if not isinstance(self.check_in_date, str) or not isinstance(
            self.check_out_date, str
        ):
            raise ValueError("Check-in and check-out dates are required.")
        self.check_in_date = self.check_in_date.strip()
        self.check_out_date = self.check_out_date.strip()
        expected_nights = calculate_nights(self.check_in_date, self.check_out_date)

        if not _is_valid_int(self.number_of_guests) or self.number_of_guests <= 0:
            raise ValueError("Number of guests must be a positive whole number.")

        if isinstance(self.price_per_night, bool) or not isinstance(
            self.price_per_night, (int, float)
        ):
            raise ValueError("Price per night must be a valid number.")
        price = float(self.price_per_night)
        if not math.isfinite(price) or price < 0:
            raise ValueError("Price per night cannot be negative.")
        self.price_per_night = round(price, 2)

        if self.total_nights is None:
            self.total_nights = expected_nights
        elif not _is_valid_int(self.total_nights) or self.total_nights != expected_nights:
            raise ValueError("Total nights does not match the check-in and check-out dates.")

        expected_total = calculate_total_price(expected_nights, self.price_per_night)
        if self.total_price is None:
            self.total_price = expected_total
        else:
            if isinstance(self.total_price, bool) or not isinstance(
                self.total_price, (int, float)
            ):
                raise ValueError("Total price must be a valid number.")
            total = round(float(self.total_price), 2)
            if abs(total - expected_total) > 0.01:
                raise ValueError(
                    "Total price must equal total nights multiplied by price per night."
                )
            self.total_price = expected_total

        if self.status not in RESERVATION_STATUSES:
            allowed = ", ".join(RESERVATION_STATUSES)
            raise ValueError(f"Reservation status must be one of: {allowed}.")

        if not isinstance(self.reservation_reference, str):
            raise ValueError("Reservation reference must be a string.")
        self.reservation_reference = self.reservation_reference.strip()

        if self.id is not None and (not _is_valid_int(self.id) or self.id <= 0):
            raise ValueError("Reservation ID must be a positive integer.")

    @classmethod
    def from_row(cls, row: Mapping[str, Any]) -> Reservation:
        """Construct a validated Reservation instance from a SQLite row mapping."""
        return cls(
            id=row["id"],
            reservation_reference=row["reservation_reference"],
            guest_id=row["guest_id"],
            room_id=row["room_id"],
            check_in_date=row["check_in_date"],
            check_out_date=row["check_out_date"],
            number_of_guests=row["number_of_guests"],
            price_per_night=row["price_per_night"],
            total_nights=row["total_nights"],
            total_price=row["total_price"],
            status=row["status"],
            created_at=row["created_at"],
        )
