"""Core reservation business logic, availability checks, and transactions."""

from __future__ import annotations

from pathlib import Path
import sqlite3
from typing import Any

from database.connection import get_connection, transaction
from models.reservation import (
    BLOCKING_RESERVATION_STATUSES,
    RESERVATION_STATUSES,
    Reservation,
    calculate_nights,
    calculate_total_price,
    generate_reservation_reference,
)


class ReservationService:
    """Manages reservation lifecycle, pricing snapshots, and conflict prevention."""

    def __init__(self, db_path: Path | str | None = None) -> None:
        self.db_path = db_path

    @staticmethod
    def _ensure_no_overlap(
        conn: sqlite3.Connection,
        room_id: int,
        check_in_date: str,
        check_out_date: str,
        *,
        exclude_reservation_id: int | None = None,
    ) -> None:
        """Raise ValueError if a blocking reservation overlaps the requested dates."""
        placeholders = ", ".join("?" for _ in BLOCKING_RESERVATION_STATUSES)
        query = (
            "SELECT reservation_reference, check_in_date, check_out_date, status "
            "FROM reservations "
            f"WHERE room_id = ? AND status IN ({placeholders}) "
            "AND ? < check_out_date AND ? > check_in_date"
        )
        params: list[object] = [
            room_id,
            *BLOCKING_RESERVATION_STATUSES,
            check_in_date,
            check_out_date,
        ]
        if exclude_reservation_id is not None:
            query += " AND id != ?"
            params.append(exclude_reservation_id)
        query += " LIMIT 1;"

        conflict = conn.execute(query, params).fetchone()
        if conflict is not None:
            raise ValueError(
                f"Room is unavailable from {check_in_date} to {check_out_date}: "
                f"conflicts with reservation {conflict['reservation_reference']} "
                f"({conflict['check_in_date']} to {conflict['check_out_date']}, "
                f"{conflict['status']})."
            )

    @staticmethod
    def _generate_unique_reference(
        conn: sqlite3.Connection, check_in_date: str
    ) -> str:
        """Generate a reservation reference guaranteed unique in the active transaction."""
        for _ in range(10):
            candidate = generate_reservation_reference(check_in_date)
            exists = conn.execute(
                "SELECT 1 FROM reservations WHERE reservation_reference = ? LIMIT 1;",
                (candidate,),
            ).fetchone()
            if exists is None:
                return candidate
        raise RuntimeError("Unable to generate a unique reservation reference.")

    def check_room_availability(
        self,
        room_id: int,
        check_in_date: str,
        check_out_date: str,
        *,
        exclude_reservation_id: int | None = None,
    ) -> tuple[bool, str]:
        """Return (is_available, message) for a room and date range."""
        try:
            calculate_nights(check_in_date, check_out_date)
        except ValueError as exc:
            return False, str(exc)

        conn = get_connection(self.db_path)
        try:
            room_row = conn.execute(
                "SELECT room_number, status FROM rooms WHERE id = ?;",
                (room_id,),
            ).fetchone()
            if room_row is None:
                return False, "Selected room does not exist."
            if room_row["status"] == "Maintenance":
                return (
                    False,
                    f"Room {room_row['room_number']} is under Maintenance.",
                )
            try:
                self._ensure_no_overlap(
                    conn,
                    room_id,
                    check_in_date,
                    check_out_date,
                    exclude_reservation_id=exclude_reservation_id,
                )
            except ValueError as exc:
                return False, str(exc)
            return True, f"Room {room_row['room_number']} is available for these dates."
        finally:
            conn.close()

    def create_reservation(
        self,
        guest_id: int,
        room_id: int,
        check_in_date: str,
        check_out_date: str,
        number_of_guests: int,
        status: str = "Pending",
    ) -> Reservation:
        """Create a reservation atomically after validating dates, capacity, and overlap."""
        if status not in ("Pending", "Confirmed"):
            raise ValueError(
                "New reservations can only be created with status 'Pending' or 'Confirmed'."
            )

        total_nights = calculate_nights(check_in_date, check_out_date)

        with transaction(self.db_path, immediate=True) as conn:
            guest_row = conn.execute(
                "SELECT id FROM guests WHERE id = ?;",
                (guest_id,),
            ).fetchone()
            if guest_row is None:
                raise ValueError("Selected guest does not exist.")

            room_row = conn.execute(
                "SELECT * FROM rooms WHERE id = ?;",
                (room_id,),
            ).fetchone()
            if room_row is None:
                raise ValueError("Selected room does not exist.")

            if room_row["status"] == "Maintenance":
                raise ValueError(
                    f"Room {room_row['room_number']} is under Maintenance and cannot be booked."
                )

            if not isinstance(number_of_guests, int) or isinstance(number_of_guests, bool) or number_of_guests <= 0:
                raise ValueError("Number of guests must be a positive whole number.")

            if number_of_guests > int(room_row["capacity"]):
                raise ValueError(
                    f"Number of guests ({number_of_guests}) exceeds Room "
                    f"{room_row['room_number']} capacity ({room_row['capacity']})."
                )

            self._ensure_no_overlap(conn, room_id, check_in_date, check_out_date)

            booked_price = round(float(room_row["price_per_night"]), 2)
            total_price = calculate_total_price(total_nights, booked_price)
            reference = self._generate_unique_reference(conn, check_in_date)

            reservation = Reservation(
                reservation_reference=reference,
                guest_id=guest_id,
                room_id=room_id,
                check_in_date=check_in_date,
                check_out_date=check_out_date,
                number_of_guests=number_of_guests,
                price_per_night=booked_price,
                total_nights=total_nights,
                total_price=total_price,
                status=status,
            )

            cursor = conn.execute(
                """
                INSERT INTO reservations (
                    reservation_reference,
                    guest_id,
                    room_id,
                    check_in_date,
                    check_out_date,
                    number_of_guests,
                    price_per_night,
                    total_nights,
                    total_price,
                    status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    reservation.reservation_reference,
                    reservation.guest_id,
                    reservation.room_id,
                    reservation.check_in_date,
                    reservation.check_out_date,
                    reservation.number_of_guests,
                    reservation.price_per_night,
                    reservation.total_nights,
                    reservation.total_price,
                    reservation.status,
                ),
            )
            saved = conn.execute(
                "SELECT * FROM reservations WHERE id = ?;",
                (cursor.lastrowid,),
            ).fetchone()
            return Reservation.from_row(saved)

    def update_reservation(
        self,
        reservation_id: int,
        guest_id: int,
        room_id: int,
        check_in_date: str,
        check_out_date: str,
        number_of_guests: int,
    ) -> Reservation:
        """Edit an active reservation while enforcing availability and pricing rules."""
        total_nights = calculate_nights(check_in_date, check_out_date)

        with transaction(self.db_path, immediate=True) as conn:
            existing = conn.execute(
                "SELECT * FROM reservations WHERE id = ?;",
                (reservation_id,),
            ).fetchone()
            if existing is None:
                raise ValueError("Selected reservation does not exist.")

            if existing["status"] in ("Completed", "Cancelled"):
                raise ValueError(
                    f"Cannot edit a reservation with status '{existing['status']}'."
                )

            if existing["status"] == "Checked In":
                if (
                    guest_id != existing["guest_id"]
                    or room_id != existing["room_id"]
                    or check_in_date != existing["check_in_date"]
                ):
                    raise ValueError(
                        "Cannot change guest, room, or check-in date after check-in."
                    )

            guest_row = conn.execute(
                "SELECT id FROM guests WHERE id = ?;",
                (guest_id,),
            ).fetchone()
            if guest_row is None:
                raise ValueError("Selected guest does not exist.")

            room_row = conn.execute(
                "SELECT * FROM rooms WHERE id = ?;",
                (room_id,),
            ).fetchone()
            if room_row is None:
                raise ValueError("Selected room does not exist.")

            if room_id != existing["room_id"] and room_row["status"] == "Maintenance":
                raise ValueError(
                    f"Room {room_row['room_number']} is under Maintenance and cannot be booked."
                )

            if not isinstance(number_of_guests, int) or isinstance(number_of_guests, bool) or number_of_guests <= 0:
                raise ValueError("Number of guests must be a positive whole number.")

            if number_of_guests > int(room_row["capacity"]):
                raise ValueError(
                    f"Number of guests ({number_of_guests}) exceeds Room "
                    f"{room_row['room_number']} capacity ({room_row['capacity']})."
                )

            self._ensure_no_overlap(
                conn,
                room_id,
                check_in_date,
                check_out_date,
                exclude_reservation_id=reservation_id,
            )

            # Preserve the originally booked room price when keeping the same room;
            # snapshot the new room's price if switching rooms.
            booked_price = (
                round(float(room_row["price_per_night"]), 2)
                if room_id != existing["room_id"]
                else round(float(existing["price_per_night"]), 2)
            )
            total_price = calculate_total_price(total_nights, booked_price)

            updated = Reservation(
                id=reservation_id,
                reservation_reference=existing["reservation_reference"],
                guest_id=guest_id,
                room_id=room_id,
                check_in_date=check_in_date,
                check_out_date=check_out_date,
                number_of_guests=number_of_guests,
                price_per_night=booked_price,
                total_nights=total_nights,
                total_price=total_price,
                status=existing["status"],
                created_at=existing["created_at"],
            )

            conn.execute(
                """
                UPDATE reservations
                SET
                    guest_id = ?,
                    room_id = ?,
                    check_in_date = ?,
                    check_out_date = ?,
                    number_of_guests = ?,
                    price_per_night = ?,
                    total_nights = ?,
                    total_price = ?
                WHERE id = ?;
                """,
                (
                    updated.guest_id,
                    updated.room_id,
                    updated.check_in_date,
                    updated.check_out_date,
                    updated.number_of_guests,
                    updated.price_per_night,
                    updated.total_nights,
                    updated.total_price,
                    reservation_id,
                ),
            )
            saved = conn.execute(
                "SELECT * FROM reservations WHERE id = ?;",
                (reservation_id,),
            ).fetchone()
            return Reservation.from_row(saved)

    def confirm_reservation(self, reservation_id: int) -> Reservation:
        """Confirm a pending reservation inside an atomic write transaction."""
        with transaction(self.db_path, immediate=True) as conn:
            existing = conn.execute(
                "SELECT * FROM reservations WHERE id = ?;",
                (reservation_id,),
            ).fetchone()
            if existing is None:
                raise ValueError("Selected reservation does not exist.")
            if existing["status"] != "Pending":
                raise ValueError(
                    f"Only 'Pending' reservations can be confirmed "
                    f"(current status: '{existing['status']}')."
                )

            room_row = conn.execute(
                "SELECT * FROM rooms WHERE id = ?;",
                (existing["room_id"],),
            ).fetchone()
            if room_row is None:
                raise ValueError("Associated room does not exist.")
            if room_row["status"] == "Maintenance":
                raise ValueError(
                    f"Room {room_row['room_number']} is under Maintenance."
                )
            if existing["number_of_guests"] > int(room_row["capacity"]):
                raise ValueError(
                    f"Guest count exceeds Room {room_row['room_number']} capacity."
                )

            self._ensure_no_overlap(
                conn,
                existing["room_id"],
                existing["check_in_date"],
                existing["check_out_date"],
                exclude_reservation_id=reservation_id,
            )

            conn.execute(
                "UPDATE reservations SET status = 'Confirmed' WHERE id = ?;",
                (reservation_id,),
            )
            saved = conn.execute(
                "SELECT * FROM reservations WHERE id = ?;",
                (reservation_id,),
            ).fetchone()
            return Reservation.from_row(saved)

    def cancel_reservation(self, reservation_id: int) -> Reservation:
        """Cancel a Pending or Confirmed reservation so the room becomes available."""
        with transaction(self.db_path, immediate=True) as conn:
            existing = conn.execute(
                "SELECT * FROM reservations WHERE id = ?;",
                (reservation_id,),
            ).fetchone()
            if existing is None:
                raise ValueError("Selected reservation does not exist.")
            if existing["status"] not in ("Pending", "Confirmed"):
                raise ValueError(
                    f"Cannot cancel a reservation with status '{existing['status']}'."
                )

            conn.execute(
                "UPDATE reservations SET status = 'Cancelled' WHERE id = ?;",
                (reservation_id,),
            )
            saved = conn.execute(
                "SELECT * FROM reservations WHERE id = ?;",
                (reservation_id,),
            ).fetchone()
            return Reservation.from_row(saved)

    def check_in_reservation(self, reservation_id: int) -> Reservation:
        """Check in a Confirmed reservation and mark its room as Occupied."""
        with transaction(self.db_path, immediate=True) as conn:
            existing = conn.execute(
                "SELECT * FROM reservations WHERE id = ?;",
                (reservation_id,),
            ).fetchone()
            if existing is None:
                raise ValueError("Selected reservation does not exist.")
            if existing["status"] != "Confirmed":
                raise ValueError(
                    f"Only 'Confirmed' reservations can be checked in "
                    f"(current status: '{existing['status']}')."
                )

            room_row = conn.execute(
                "SELECT * FROM rooms WHERE id = ?;",
                (existing["room_id"],),
            ).fetchone()
            if room_row is None:
                raise ValueError("Associated room does not exist.")
            if room_row["status"] == "Maintenance":
                raise ValueError(
                    f"Room {room_row['room_number']} is under Maintenance."
                )
            if room_row["status"] == "Occupied":
                raise ValueError(
                    f"Room {room_row['room_number']} is already Occupied."
                )

            other_checked_in = conn.execute(
                """
                SELECT reservation_reference FROM reservations
                WHERE room_id = ? AND status = 'Checked In' AND id != ?
                LIMIT 1;
                """,
                (existing["room_id"], reservation_id),
            ).fetchone()
            if other_checked_in is not None:
                raise ValueError(
                    f"Room {room_row['room_number']} already has an active check-in "
                    f"({other_checked_in['reservation_reference']})."
                )

            self._ensure_no_overlap(
                conn,
                existing["room_id"],
                existing["check_in_date"],
                existing["check_out_date"],
                exclude_reservation_id=reservation_id,
            )

            conn.execute(
                "UPDATE reservations SET status = 'Checked In' WHERE id = ?;",
                (reservation_id,),
            )
            conn.execute(
                "UPDATE rooms SET status = 'Occupied' WHERE id = ?;",
                (existing["room_id"],),
            )
            saved = conn.execute(
                "SELECT * FROM reservations WHERE id = ?;",
                (reservation_id,),
            ).fetchone()
            return Reservation.from_row(saved)

    def check_out_reservation(self, reservation_id: int) -> Reservation:
        """Check out a Checked In reservation and set its room back to Available."""
        with transaction(self.db_path, immediate=True) as conn:
            existing = conn.execute(
                "SELECT * FROM reservations WHERE id = ?;",
                (reservation_id,),
            ).fetchone()
            if existing is None:
                raise ValueError("Selected reservation does not exist.")
            if existing["status"] != "Checked In":
                raise ValueError(
                    f"Only 'Checked In' reservations can be checked out "
                    f"(current status: '{existing['status']}')."
                )

            conn.execute(
                "UPDATE reservations SET status = 'Completed' WHERE id = ?;",
                (reservation_id,),
            )
            conn.execute(
                "UPDATE rooms SET status = 'Available' WHERE id = ? AND status = 'Occupied';",
                (existing["room_id"],),
            )
            saved = conn.execute(
                "SELECT * FROM reservations WHERE id = ?;",
                (reservation_id,),
            ).fetchone()
            return Reservation.from_row(saved)

    def get_reservation(self, reservation_id: int) -> dict[str, Any]:
        """Return full reservation details joined with guest and room fields."""
        conn = get_connection(self.db_path)
        try:
            row = conn.execute(
                """
                SELECT
                    r.*,
                    g.full_name AS guest_name,
                    g.email AS guest_email,
                    g.phone AS guest_phone,
                    g.identity_number AS guest_identity_number,
                    rm.room_number,
                    rm.room_type,
                    rm.capacity AS room_capacity,
                    rm.status AS room_status
                FROM reservations r
                INNER JOIN guests g ON g.id = r.guest_id
                INNER JOIN rooms rm ON rm.id = r.room_id
                WHERE r.id = ?;
                """,
                (reservation_id,),
            ).fetchone()
            if row is None:
                raise ValueError("Reservation not found.")
            return dict(row)
        finally:
            conn.close()

    def list_reservations(
        self, search: str = "", status: str = "All"
    ) -> list[dict[str, Any]]:
        """List reservations matching search criteria and optional status filter."""
        query = """
            SELECT
                r.*,
                g.full_name AS guest_name,
                g.phone AS guest_phone,
                rm.room_number,
                rm.room_type
            FROM reservations r
            INNER JOIN guests g ON g.id = r.guest_id
            INNER JOIN rooms rm ON rm.id = r.room_id
            WHERE 1=1
        """
        params: list[object] = []

        cleaned_search = search.strip()
        if cleaned_search:
            query += (
                " AND (r.reservation_reference LIKE ?"
                " OR g.full_name LIKE ?"
                " OR COALESCE(g.phone, '') LIKE ?"
                " OR rm.room_number LIKE ?"
                " OR r.check_in_date LIKE ?"
                " OR r.check_out_date LIKE ?)"
            )
            pattern = f"%{cleaned_search}%"
            params.extend([pattern, pattern, pattern, pattern, pattern, pattern])

        cleaned_status = status.strip()
        if cleaned_status and cleaned_status not in ("All", "All Statuses"):
            if cleaned_status not in RESERVATION_STATUSES:
                raise ValueError(f"Unsupported reservation status filter: {cleaned_status}")
            query += " AND r.status = ?"
            params.append(cleaned_status)

        query += " ORDER BY r.check_in_date DESC, r.id DESC;"

        conn = get_connection(self.db_path)
        try:
            rows = conn.execute(query, params).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()
