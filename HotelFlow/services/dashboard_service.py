"""Dashboard metrics and today's activity queries for HotelFlow."""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Any

from database.connection import get_connection
from models.reservation import parse_iso_date


class DashboardService:
    """Provides real-time operational KPIs directly from SQLite queries."""

    def __init__(self, db_path: Path | str | None = None) -> None:
        self.db_path = db_path

    def get_kpis(self, today: str | None = None) -> dict[str, int]:
        """Return dashboard room and reservation KPIs for the given ISO date."""
        target_date = (
            parse_iso_date(today, "Date").isoformat()
            if today is not None
            else date.today().isoformat()
        )

        conn = get_connection(self.db_path)
        try:
            room_row = conn.execute(
                """
                SELECT
                    COUNT(*) AS total_rooms,
                    COALESCE(SUM(CASE WHEN status = 'Available' THEN 1 ELSE 0 END), 0) AS available_rooms,
                    COALESCE(SUM(CASE WHEN status = 'Occupied' THEN 1 ELSE 0 END), 0) AS occupied_rooms
                FROM rooms;
                """
            ).fetchone()

            res_row = conn.execute(
                """
                SELECT
                    COUNT(*) AS total_reservations,
                    COALESCE(
                        SUM(
                            CASE
                                WHEN check_in_date = ? AND status != 'Cancelled' THEN 1
                                ELSE 0
                            END
                        ),
                        0
                    ) AS today_check_ins,
                    COALESCE(
                        SUM(
                            CASE
                                WHEN check_out_date = ? AND status != 'Cancelled' THEN 1
                                ELSE 0
                            END
                        ),
                        0
                    ) AS today_check_outs
                FROM reservations;
                """,
                (target_date, target_date),
            ).fetchone()

            return {
                "total_rooms": int(room_row["total_rooms"]),
                "available_rooms": int(room_row["available_rooms"]),
                "occupied_rooms": int(room_row["occupied_rooms"]),
                "total_reservations": int(res_row["total_reservations"]),
                "today_check_ins": int(res_row["today_check_ins"]),
                "today_check_outs": int(res_row["today_check_outs"]),
            }
        finally:
            conn.close()

    def get_today_activity(self, today: str | None = None) -> list[dict[str, Any]]:
        """Return today's non-cancelled check-in and check-out reservations."""
        target_date = (
            parse_iso_date(today, "Date").isoformat()
            if today is not None
            else date.today().isoformat()
        )

        conn = get_connection(self.db_path)
        try:
            rows = conn.execute(
                """
                SELECT
                    r.id,
                    r.reservation_reference,
                    g.full_name AS guest_name,
                    rm.room_number,
                    r.check_in_date,
                    r.check_out_date,
                    r.status,
                    CASE
                        WHEN r.check_in_date = ? AND r.check_out_date = ? THEN 'Check-In / Check-Out'
                        WHEN r.check_in_date = ? THEN 'Check-In'
                        ELSE 'Check-Out'
                    END AS activity_type
                FROM reservations r
                INNER JOIN guests g ON g.id = r.guest_id
                INNER JOIN rooms rm ON rm.id = r.room_id
                WHERE r.status != 'Cancelled'
                  AND (r.check_in_date = ? OR r.check_out_date = ?)
                ORDER BY r.check_in_date ASC, rm.room_number ASC;
                """,
                (target_date, target_date, target_date, target_date, target_date),
            ).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()
