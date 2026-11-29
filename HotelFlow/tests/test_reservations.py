"""Comprehensive reservation business rules and SQLite integrity tests."""

from __future__ import annotations

from pathlib import Path
import sqlite3
import tempfile
import unittest

from database.connection import get_connection, initialize_database, transaction
from services.dashboard_service import DashboardService
from services.guest_service import GuestService
from services.reservation_service import ReservationService
from services.room_service import RoomService


class TestReservationsAndDatabase(unittest.TestCase):
    """Tests reservation validation, overlap rules, pricing, lifecycle, and SQLite safety."""

    def setUp(self) -> None:
        self._tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmp_dir.name) / "test_reservations.db"
        initialize_database(self.db_path)

        self.room_service = RoomService(self.db_path)
        self.guest_service = GuestService(self.db_path)
        self.reservation_service = ReservationService(self.db_path)
        self.dashboard_service = DashboardService(self.db_path)

        self.room = self.room_service.create_room("101", "Double", 2, 120.0)
        self.guest_a = self.guest_service.create_guest("Guest One", phone="555-1111")
        self.guest_b = self.guest_service.create_guest("Guest Two", phone="555-2222")

    def tearDown(self) -> None:
        self._tmp_dir.cleanup()

    def test_create_valid_reservation_and_calculations(self) -> None:
        res = self.reservation_service.create_reservation(
            guest_id=self.guest_a.id,  # type: ignore[arg-type]
            room_id=self.room.id,  # type: ignore[arg-type]
            check_in_date="2026-12-01",
            check_out_date="2026-12-05",
            number_of_guests=2,
        )
        self.assertTrue(res.reservation_reference.startswith("HF-20261201-"))
        self.assertEqual(res.total_nights, 4)
        self.assertEqual(res.price_per_night, 120.0)
        self.assertEqual(res.total_price, 480.0)
        self.assertEqual(res.status, "Pending")

    def test_reject_invalid_dates(self) -> None:
        invalid_pairs = [
            ("2026-12-05", "2026-12-05"),  # same day
            ("2026-12-06", "2026-12-04"),  # check-out before check-in
            ("2026/12/01", "2026-12-03"),  # wrong format
            ("2026-02-30", "2026-03-02"),  # invalid calendar date
        ]
        for check_in, check_out in invalid_pairs:
            with self.subTest(check_in=check_in, check_out=check_out):
                with self.assertRaises(ValueError):
                    self.reservation_service.create_reservation(
                        guest_id=self.guest_a.id,  # type: ignore[arg-type]
                        room_id=self.room.id,  # type: ignore[arg-type]
                        check_in_date=check_in,
                        check_out_date=check_out,
                        number_of_guests=1,
                    )

    def test_reject_guests_exceeding_room_capacity(self) -> None:
        with self.assertRaises(ValueError):
            self.reservation_service.create_reservation(
                guest_id=self.guest_a.id,  # type: ignore[arg-type]
                room_id=self.room.id,  # type: ignore[arg-type]
                check_in_date="2026-12-01",
                check_out_date="2026-12-03",
                number_of_guests=3,
            )

    def test_reject_overlapping_reservations(self) -> None:
        self.reservation_service.create_reservation(
            guest_id=self.guest_a.id,  # type: ignore[arg-type]
            room_id=self.room.id,  # type: ignore[arg-type]
            check_in_date="2026-12-10",
            check_out_date="2026-12-15",
            number_of_guests=1,
            status="Confirmed",
        )

        overlapping_ranges = [
            ("2026-12-10", "2026-12-15"),  # exact match
            ("2026-12-08", "2026-12-12"),  # overlaps start
            ("2026-12-13", "2026-12-18"),  # overlaps end
            ("2026-12-11", "2026-12-14"),  # inside existing
            ("2026-12-05", "2026-12-20"),  # encloses existing
        ]
        for check_in, check_out in overlapping_ranges:
            with self.subTest(check_in=check_in, check_out=check_out):
                with self.assertRaises(ValueError):
                    self.reservation_service.create_reservation(
                        guest_id=self.guest_b.id,  # type: ignore[arg-type]
                        room_id=self.room.id,  # type: ignore[arg-type]
                        check_in_date=check_in,
                        check_out_date=check_out,
                        number_of_guests=1,
                    )

    def test_allow_non_overlapping_and_same_day_turnover(self) -> None:
        self.reservation_service.create_reservation(
            guest_id=self.guest_a.id,  # type: ignore[arg-type]
            room_id=self.room.id,  # type: ignore[arg-type]
            check_in_date="2026-12-10",
            check_out_date="2026-12-15",
            number_of_guests=1,
            status="Confirmed",
        )

        # Ends exactly on existing check-in date
        before = self.reservation_service.create_reservation(
            guest_id=self.guest_b.id,  # type: ignore[arg-type]
            room_id=self.room.id,  # type: ignore[arg-type]
            check_in_date="2026-12-07",
            check_out_date="2026-12-10",
            number_of_guests=1,
        )
        # Starts exactly on existing check-out date
        after = self.reservation_service.create_reservation(
            guest_id=self.guest_b.id,  # type: ignore[arg-type]
            room_id=self.room.id,  # type: ignore[arg-type]
            check_in_date="2026-12-15",
            check_out_date="2026-12-18",
            number_of_guests=2,
        )
        self.assertEqual(before.total_nights, 3)
        self.assertEqual(after.total_nights, 3)

    def test_cancelled_reservation_does_not_block_replacement(self) -> None:
        first = self.reservation_service.create_reservation(
            guest_id=self.guest_a.id,  # type: ignore[arg-type]
            room_id=self.room.id,  # type: ignore[arg-type]
            check_in_date="2026-12-20",
            check_out_date="2026-12-24",
            number_of_guests=1,
            status="Confirmed",
        )
        cancelled = self.reservation_service.cancel_reservation(first.id)  # type: ignore[arg-type]
        self.assertEqual(cancelled.status, "Cancelled")

        replacement = self.reservation_service.create_reservation(
            guest_id=self.guest_b.id,  # type: ignore[arg-type]
            room_id=self.room.id,  # type: ignore[arg-type]
            check_in_date="2026-12-20",
            check_out_date="2026-12-24",
            number_of_guests=2,
            status="Confirmed",
        )
        self.assertEqual(replacement.status, "Confirmed")
        self.assertEqual(replacement.total_price, 480.0)

    def test_preserve_booked_room_price_after_room_price_changes(self) -> None:
        res = self.reservation_service.create_reservation(
            guest_id=self.guest_a.id,  # type: ignore[arg-type]
            room_id=self.room.id,  # type: ignore[arg-type]
            check_in_date="2026-12-01",
            check_out_date="2026-12-04",
            number_of_guests=1,
        )
        self.assertEqual(res.price_per_night, 120.0)
        self.assertEqual(res.total_price, 360.0)

        # Later room rate increases from 120 to 200
        self.room_service.update_room(
            room_id=self.room.id,  # type: ignore[arg-type]
            room_number="101",
            room_type="Double",
            capacity=2,
            price_per_night=200.0,
            status="Available",
        )

        saved = self.reservation_service.get_reservation(res.id)  # type: ignore[arg-type]
        self.assertEqual(saved["price_per_night"], 120.0)
        self.assertEqual(saved["total_price"], 360.0)

        # Updating dates on the same room preserves the originally booked price
        edited = self.reservation_service.update_reservation(
            reservation_id=res.id,  # type: ignore[arg-type]
            guest_id=self.guest_a.id,  # type: ignore[arg-type]
            room_id=self.room.id,  # type: ignore[arg-type]
            check_in_date="2026-12-01",
            check_out_date="2026-12-05",
            number_of_guests=2,
        )
        self.assertEqual(edited.price_per_night, 120.0)
        self.assertEqual(edited.total_nights, 4)
        self.assertEqual(edited.total_price, 480.0)

    def test_full_lifecycle_and_dashboard_kpis_persistence(self) -> None:
        room2 = self.room_service.create_room("102", "Single", 1, 80.0)
        res = self.reservation_service.create_reservation(
            guest_id=self.guest_a.id,  # type: ignore[arg-type]
            room_id=room2.id,  # type: ignore[arg-type]
            check_in_date="2026-11-27",
            check_out_date="2026-11-29",
            number_of_guests=1,
        )
        confirmed = self.reservation_service.confirm_reservation(res.id)  # type: ignore[arg-type]
        self.assertEqual(confirmed.status, "Confirmed")

        checked_in = self.reservation_service.check_in_reservation(res.id)  # type: ignore[arg-type]
        self.assertEqual(checked_in.status, "Checked In")
        self.assertEqual(self.room_service.get_room(room2.id).status, "Occupied")  # type: ignore[arg-type]

        kpis_during_stay = self.dashboard_service.get_kpis(today="2026-11-27")
        self.assertEqual(kpis_during_stay["total_rooms"], 2)
        self.assertEqual(kpis_during_stay["available_rooms"], 1)
        self.assertEqual(kpis_during_stay["occupied_rooms"], 1)
        self.assertEqual(kpis_during_stay["total_reservations"], 1)
        self.assertEqual(kpis_during_stay["today_check_ins"], 1)
        self.assertEqual(kpis_during_stay["today_check_outs"], 0)

        checked_out = self.reservation_service.check_out_reservation(res.id)  # type: ignore[arg-type]
        self.assertEqual(checked_out.status, "Completed")
        self.assertEqual(self.room_service.get_room(room2.id).status, "Available")  # type: ignore[arg-type]

        # Verify persistence via a fresh service instance reading the same DB file
        fresh_dashboard = DashboardService(self.db_path)
        kpis_after = fresh_dashboard.get_kpis(today="2026-11-29")
        self.assertEqual(kpis_after["available_rooms"], 2)
        self.assertEqual(kpis_after["occupied_rooms"], 0)
        self.assertEqual(kpis_after["today_check_outs"], 1)

    def test_database_foreign_keys_constraints_and_rollback(self) -> None:
        conn = get_connection(self.db_path)
        try:
            fk_status = conn.execute("PRAGMA foreign_keys;").fetchone()[0]
            self.assertEqual(fk_status, 1)

            # Invalid guest_id/room_id rejected by SQLite foreign keys
            with self.assertRaises(sqlite3.IntegrityError):
                conn.execute(
                    """
                    INSERT INTO reservations (
                        reservation_reference, guest_id, room_id,
                        check_in_date, check_out_date, number_of_guests,
                        price_per_night, total_nights, total_price, status
                    ) VALUES ('HF-TEST-FK', 99999, ?, '2026-12-01', '2026-12-02', 1, 100.0, 1, 100.0, 'Pending');
                    """,
                    (self.room.id,),
                )

            # Check constraint rejects check_out <= check_in at SQL level
            with self.assertRaises(sqlite3.IntegrityError):
                conn.execute(
                    """
                    INSERT INTO reservations (
                        reservation_reference, guest_id, room_id,
                        check_in_date, check_out_date, number_of_guests,
                        price_per_night, total_nights, total_price, status
                    ) VALUES ('HF-TEST-DATE', ?, ?, '2026-12-05', '2026-12-05', 1, 100.0, 1, 100.0, 'Pending');
                    """,
                    (self.guest_a.id, self.room.id),
                )
        finally:
            conn.close()

        # Invalid references also rejected cleanly by service
        with self.assertRaises(ValueError):
            self.reservation_service.create_reservation(
                guest_id=99999,
                room_id=self.room.id,  # type: ignore[arg-type]
                check_in_date="2026-12-01",
                check_out_date="2026-12-03",
                number_of_guests=1,
            )

        # Transaction rolls back completely after failure
        with self.assertRaises(RuntimeError):
            with transaction(self.db_path) as tx:
                tx.execute(
                    "INSERT INTO rooms (room_number, room_type, capacity, price_per_night) "
                    "VALUES ('999', 'Suite', 4, 300.0);"
                )
                raise RuntimeError("Simulated transaction failure")

        self.assertEqual(self.room_service.list_rooms(search="999"), [])

    def test_check_room_availability_helper(self) -> None:
        ok, msg = self.reservation_service.check_room_availability(
            self.room.id,  # type: ignore[arg-type]
            "2026-12-10",
            "2026-12-13",
        )
        self.assertTrue(ok)
        self.assertIn("available", msg.lower())

        booked = self.reservation_service.create_reservation(
            guest_id=self.guest_a.id,  # type: ignore[arg-type]
            room_id=self.room.id,  # type: ignore[arg-type]
            check_in_date="2026-12-10",
            check_out_date="2026-12-13",
            number_of_guests=1,
            status="Confirmed",
        )
        ok_conflict, conflict_msg = self.reservation_service.check_room_availability(
            self.room.id,  # type: ignore[arg-type]
            "2026-12-11",
            "2026-12-14",
        )
        self.assertFalse(ok_conflict)
        self.assertIn("conflicts", conflict_msg.lower())

        # Excluding the reservation itself allows editing its dates
        ok_self, _ = self.reservation_service.check_room_availability(
            self.room.id,  # type: ignore[arg-type]
            "2026-12-10",
            "2026-12-14",
            exclude_reservation_id=booked.id,
        )
        self.assertTrue(ok_self)


if __name__ == "__main__":
    unittest.main()
