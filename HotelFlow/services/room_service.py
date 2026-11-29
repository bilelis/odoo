"""Business logic and SQLite persistence for hotel rooms."""

from __future__ import annotations

from pathlib import Path
import sqlite3

from database.connection import get_connection, transaction
from models.room import ROOM_TYPES, Room


class RoomService:
    """Manages CRUD, search, filtering, and safe deletion for rooms."""

    def __init__(self, db_path: Path | str | None = None) -> None:
        self.db_path = db_path

    def create_room(
        self,
        room_number: str,
        room_type: str,
        capacity: int,
        price_per_night: float,
        status: str = "Available",
    ) -> Room:
        """Validate and create a new room record."""
        room = Room(
            room_number=room_number,
            room_type=room_type,
            capacity=capacity,
            price_per_night=price_per_night,
            status=status,
        )

        with transaction(self.db_path, immediate=True) as conn:
            duplicate = conn.execute(
                "SELECT id FROM rooms WHERE room_number = ?;",
                (room.room_number,),
            ).fetchone()
            if duplicate is not None:
                raise ValueError(f"Room number '{room.room_number}' already exists.")

            try:
                cursor = conn.execute(
                    """
                    INSERT INTO rooms (room_number, room_type, capacity, price_per_night, status)
                    VALUES (?, ?, ?, ?, ?);
                    """,
                    (
                        room.room_number,
                        room.room_type,
                        room.capacity,
                        room.price_per_night,
                        room.status,
                    ),
                )
            except sqlite3.IntegrityError as exc:
                raise ValueError(
                    f"Room number '{room.room_number}' could not be saved."
                ) from exc

            row = conn.execute(
                "SELECT * FROM rooms WHERE id = ?;",
                (cursor.lastrowid,),
            ).fetchone()
            return Room.from_row(row)

    def update_room(
        self,
        room_id: int,
        room_number: str,
        room_type: str,
        capacity: int,
        price_per_night: float,
        status: str,
    ) -> Room:
        """Validate and update an existing room while preserving past bookings."""
        room = Room(
            id=room_id,
            room_number=room_number,
            room_type=room_type,
            capacity=capacity,
            price_per_night=price_per_night,
            status=status,
        )

        with transaction(self.db_path, immediate=True) as conn:
            existing = conn.execute(
                "SELECT * FROM rooms WHERE id = ?;",
                (room_id,),
            ).fetchone()
            if existing is None:
                raise ValueError("Selected room does not exist.")

            duplicate = conn.execute(
                "SELECT id FROM rooms WHERE room_number = ? AND id != ?;",
                (room.room_number, room_id),
            ).fetchone()
            if duplicate is not None:
                raise ValueError(f"Room number '{room.room_number}' already exists.")

            checked_in = conn.execute(
                """
                SELECT id FROM reservations
                WHERE room_id = ? AND status = 'Checked In'
                LIMIT 1;
                """,
                (room_id,),
            ).fetchone()
            if checked_in is not None and room.status != "Occupied":
                raise ValueError(
                    "Cannot change room status while a guest is currently checked in."
                )

            max_guest_row = conn.execute(
                """
                SELECT MAX(number_of_guests) AS max_guests
                FROM reservations
                WHERE room_id = ? AND status IN ('Pending', 'Confirmed', 'Checked In');
                """,
                (room_id,),
            ).fetchone()
            max_guests = max_guest_row["max_guests"] if max_guest_row else None
            if max_guests is not None and room.capacity < int(max_guests):
                raise ValueError(
                    f"Capacity cannot be less than {max_guests} because an active "
                    "reservation requires it."
                )

            conn.execute(
                """
                UPDATE rooms
                SET room_number = ?, room_type = ?, capacity = ?, price_per_night = ?, status = ?
                WHERE id = ?;
                """,
                (
                    room.room_number,
                    room.room_type,
                    room.capacity,
                    room.price_per_night,
                    room.status,
                    room_id,
                ),
            )
            row = conn.execute(
                "SELECT * FROM rooms WHERE id = ?;",
                (room_id,),
            ).fetchone()
            return Room.from_row(row)

    def get_room(self, room_id: int) -> Room:
        """Fetch a single room by ID."""
        conn = get_connection(self.db_path)
        try:
            row = conn.execute(
                "SELECT * FROM rooms WHERE id = ?;",
                (room_id,),
            ).fetchone()
            if row is None:
                raise ValueError("Room not found.")
            return Room.from_row(row)
        finally:
            conn.close()

    def list_rooms(self, search: str = "", room_type: str = "All") -> list[Room]:
        """List rooms filtered by search text and optional room type."""
        query = "SELECT * FROM rooms WHERE 1=1"
        params: list[object] = []

        cleaned_search = search.strip()
        if cleaned_search:
            query += " AND (room_number LIKE ? OR room_type LIKE ? OR status LIKE ?)"
            pattern = f"%{cleaned_search}%"
            params.extend([pattern, pattern, pattern])

        cleaned_type = room_type.strip()
        if cleaned_type and cleaned_type not in ("All", "All Types"):
            if cleaned_type not in ROOM_TYPES:
                raise ValueError(f"Unsupported room type filter: {cleaned_type}")
            query += " AND room_type = ?"
            params.append(cleaned_type)

        query += " ORDER BY room_number ASC, id ASC;"

        conn = get_connection(self.db_path)
        try:
            rows = conn.execute(query, params).fetchall()
            return [Room.from_row(row) for row in rows]
        finally:
            conn.close()

    def delete_room(self, room_id: int) -> None:
        """Delete a room only when no reservations reference it."""
        with transaction(self.db_path, immediate=True) as conn:
            existing = conn.execute(
                "SELECT room_number FROM rooms WHERE id = ?;",
                (room_id,),
            ).fetchone()
            if existing is None:
                raise ValueError("Selected room does not exist.")

            ref_row = conn.execute(
                "SELECT COUNT(*) AS count FROM reservations WHERE room_id = ?;",
                (room_id,),
            ).fetchone()
            if int(ref_row["count"]) > 0:
                raise ValueError(
                    f"Cannot delete room '{existing['room_number']}' because it has "
                    "existing reservation records."
                )

            conn.execute("DELETE FROM rooms WHERE id = ?;", (room_id,))
