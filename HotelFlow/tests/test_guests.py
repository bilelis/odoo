"""Unit and service tests for Guest validation, CRUD, search, and history."""

from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from database.connection import initialize_database
from services.guest_service import GuestService
from services.reservation_service import ReservationService
from services.room_service import RoomService


class TestGuests(unittest.TestCase):
    """Tests guest creation, updates, search, validation, and reservation history."""

    def setUp(self) -> None:
        self._tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmp_dir.name) / "test_guests.db"
        initialize_database(self.db_path)
        self.guest_service = GuestService(self.db_path)
        self.room_service = RoomService(self.db_path)
        self.reservation_service = ReservationService(self.db_path)

    def tearDown(self) -> None:
        self._tmp_dir.cleanup()

    def test_create_guest_and_validation(self) -> None:
        guest = self.guest_service.create_guest(
            full_name="Omar Haddad",
            email="omar.haddad@example.com",
            phone="+212 600 112233",
            identity_number="ID-99881",
        )
        self.assertIsNotNone(guest.id)
        self.assertEqual(guest.full_name, "Omar Haddad")
        self.assertEqual(guest.email, "omar.haddad@example.com")

        with self.assertRaises(ValueError):
            self.guest_service.create_guest(full_name="   ")
        with self.assertRaises(ValueError):
            self.guest_service.create_guest(full_name="Test User", email="not-an-email")
        with self.assertRaises(ValueError):
            self.guest_service.create_guest(full_name="Test User", phone="invalid-phone")

    def test_update_guest_information(self) -> None:
        guest = self.guest_service.create_guest(
            full_name="Nadia Benali",
            email="nadia@example.com",
            phone="555-0101",
            identity_number="P12345",
        )
        updated = self.guest_service.update_guest(
            guest_id=guest.id,  # type: ignore[arg-type]
            full_name="Nadia Benali-Mansour",
            email="nadia.m@example.com",
            phone="555-0199",
            identity_number="P99999",
        )
        self.assertEqual(updated.full_name, "Nadia Benali-Mansour")
        self.assertEqual(updated.email, "nadia.m@example.com")
        self.assertEqual(updated.phone, "555-0199")
        self.assertEqual(updated.identity_number, "P99999")

    def test_search_guests(self) -> None:
        self.guest_service.create_guest(
            "Liam Johnson",
            email="liam@hoteltest.com",
            phone="555-1001",
            identity_number="PASS-101",
        )
        self.guest_service.create_guest(
            "Sofia Martinez",
            email="sofia@hoteltest.com",
            phone="555-2002",
            identity_number="PASS-202",
        )

        by_name = self.guest_service.list_guests("Sofia")
        self.assertEqual(len(by_name), 1)
        self.assertEqual(by_name[0].full_name, "Sofia Martinez")

        by_phone = self.guest_service.list_guests("1001")
        self.assertEqual(len(by_phone), 1)
        self.assertEqual(by_phone[0].full_name, "Liam Johnson")

        by_identity = self.guest_service.list_guests("PASS-202")
        self.assertEqual(len(by_identity), 1)
        self.assertEqual(by_identity[0].full_name, "Sofia Martinez")

    def test_guest_reservation_history(self) -> None:
        guest = self.guest_service.create_guest("Karim Ziani", phone="555-3344")
        room = self.room_service.create_room("108", "Double", 2, 125.0)
        res = self.reservation_service.create_reservation(
            guest_id=guest.id,  # type: ignore[arg-type]
            room_id=room.id,  # type: ignore[arg-type]
            check_in_date="2026-12-01",
            check_out_date="2026-12-04",
            number_of_guests=2,
        )

        history = self.guest_service.get_guest_reservation_history(guest.id)  # type: ignore[arg-type]
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["reservation_reference"], res.reservation_reference)
        self.assertEqual(history[0]["room_number"], "108")
        self.assertEqual(history[0]["total_nights"], 3)
        self.assertEqual(history[0]["total_price"], 375.0)


if __name__ == "__main__":
    unittest.main()
