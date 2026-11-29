"""Business logic and SQLite persistence for hotel guests."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from database.connection import get_connection, transaction
from models.guest import Guest


class GuestService:
    """Manages guest creation, updates, search, and reservation history queries."""

    def __init__(self, db_path: Path | str | None = None) -> None:
        self.db_path = db_path

    def create_guest(
        self,
        full_name: str,
        email: str | None = None,
        phone: str | None = None,
        identity_number: str | None = None,
    ) -> Guest:
        """Validate and create a new guest record."""
        guest = Guest(
            full_name=full_name,
            email=email,
            phone=phone,
            identity_number=identity_number,
        )

        with transaction(self.db_path, immediate=True) as conn:
            cursor = conn.execute(
                """
                INSERT INTO guests (full_name, email, phone, identity_number)
                VALUES (?, ?, ?, ?);
                """,
                (guest.full_name, guest.email, guest.phone, guest.identity_number),
            )
            row = conn.execute(
                "SELECT * FROM guests WHERE id = ?;",
                (cursor.lastrowid,),
            ).fetchone()
            return Guest.from_row(row)

    def update_guest(
        self,
        guest_id: int,
        full_name: str,
        email: str | None = None,
        phone: str | None = None,
        identity_number: str | None = None,
    ) -> Guest:
        """Validate and update an existing guest record."""
        guest = Guest(
            id=guest_id,
            full_name=full_name,
            email=email,
            phone=phone,
            identity_number=identity_number,
        )

        with transaction(self.db_path, immediate=True) as conn:
            existing = conn.execute(
                "SELECT id FROM guests WHERE id = ?;",
                (guest_id,),
            ).fetchone()
            if existing is None:
                raise ValueError("Selected guest does not exist.")

            conn.execute(
                """
                UPDATE guests
                SET full_name = ?, email = ?, phone = ?, identity_number = ?
                WHERE id = ?;
                """,
                (
                    guest.full_name,
                    guest.email,
                    guest.phone,
                    guest.identity_number,
                    guest_id,
                ),
            )
            row = conn.execute(
                "SELECT * FROM guests WHERE id = ?;",
                (guest_id,),
            ).fetchone()
            return Guest.from_row(row)

    def get_guest(self, guest_id: int) -> Guest:
        """Fetch a single guest by ID."""
        conn = get_connection(self.db_path)
        try:
            row = conn.execute(
                "SELECT * FROM guests WHERE id = ?;",
                (guest_id,),
            ).fetchone()
            if row is None:
                raise ValueError("Guest not found.")
            return Guest.from_row(row)
        finally:
            conn.close()

    def list_guests(self, search: str = "") -> list[Guest]:
        """List guests matching optional name, email, phone, or identity search."""
        query = "SELECT * FROM guests"
        params: list[object] = []

        cleaned_search = search.strip()
        if cleaned_search:
            query += (
                " WHERE full_name LIKE ?"
                " OR COALESCE(email, '') LIKE ?"
                " OR COALESCE(phone, '') LIKE ?"
                " OR COALESCE(identity_number, '') LIKE ?"
            )
            pattern = f"%{cleaned_search}%"
            params.extend([pattern, pattern, pattern, pattern])

        query += " ORDER BY full_name ASC, id ASC;"

        conn = get_connection(self.db_path)
        try:
            rows = conn.execute(query, params).fetchall()
            return [Guest.from_row(row) for row in rows]
        finally:
            conn.close()

    def get_guest_reservation_history(self, guest_id: int) -> list[dict[str, Any]]:
        """Return all reservations for a guest ordered from newest to oldest."""
        conn = get_connection(self.db_path)
        try:
            guest_row = conn.execute(
                "SELECT id FROM guests WHERE id = ?;",
                (guest_id,),
            ).fetchone()
            if guest_row is None:
                raise ValueError("Guest not found.")

            rows = conn.execute(
                """
                SELECT
                    r.id,
                    r.reservation_reference,
                    r.room_id,
                    rm.room_number,
                    rm.room_type,
                    r.check_in_date,
                    r.check_out_date,
                    r.number_of_guests,
                    r.price_per_night,
                    r.total_nights,
                    r.total_price,
                    r.status,
                    r.created_at
                FROM reservations r
                INNER JOIN rooms rm ON rm.id = r.room_id
                WHERE r.guest_id = ?
                ORDER BY r.check_in_date DESC, r.id DESC;
                """,
                (guest_id,),
            ).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()
