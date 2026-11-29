"""Unit and service tests for Room validation, CRUD, search, and safe deletion."""

from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from database.connection import initialize_database
from models.room import Room
from services.guest_service import GuestService
from services.reservation_service import ReservationService
from services.room_service import RoomService


class TestRooms(unittest.TestCase):
    """Tests room creation, validation, search, filtering, and deletion rules."""

    def setUp(self) -> None:
        self._tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmp_dir.name) / "test_rooms.db"
        initialize_database(self.db_path)
        self.room_service = RoomService(self.db_path)
        self.guest_service = GuestService(self.db_path)
        self.reservation_service = ReservationService(self.db_path)

    def tearDown(self) -> None:
        self._tmp_dir.cleanup()

    def test_create_room_success(self) -> None:
        room = self.room_service.create_room(
            room_number="101",
            room_type="Single",
            capacity=1,
            price_per_night=85.5,
        )
        self.assertIsNotNone(room.id)
        self.assertEqual(room.room_number, "101")
        self.assertEqual(room.room_type, "Single")
        self.assertEqual(room.capacity, 1)
        self.assertEqual(room.price_per_night, 85.5)
        self.assertEqual(room.status, "Available")

    def test_reject_duplicate_room_number(self) -> None:
        self.room_service.create_room("201", "Double", 2, 120.0)
        with self.assertRaises(ValueError):
            self.room_service.create_room("201", "Suite", 4, 220.0)

    def test_reject_invalid_capacity(self) -> None:
        for bad_capacity in (0, -2, True, "2"):
            with self.subTest(capacity=bad_capacity):
                with self.assertRaises(ValueError):
                    Room(
                        room_number="102",
                        room_type="Single",
                        capacity=bad_capacity,  # type: ignore[arg-type]
                        price_per_night=90.0,
                    )

    def test_reject_negative_room_price(self) -> None:
        with self.assertRaises(ValueError):
            self.room_service.create_room("103", "Single", 1, -10.0)

    def test_reject_invalid_room_type_and_status(self) -> None:
        with self.assertRaises(ValueError):
            self.room_service.create_room("104", "Penthouse", 2, 150.0)
        with self.assertRaises(ValueError):
            self.room_service.create_room("105", "Double", 2, 150.0, status="Dirty")

    def test_search_and_filter_rooms(self) -> None:
        self.room_service.create_room("101", "Single", 1, 80.0)
        self.room_service.create_room("102", "Double", 2, 130.0)
        self.room_service.create_room("301", "Suite", 4, 250.0)

        suites = self.room_service.list_rooms(room_type="Suite")
        self.assertEqual([r.room_number for r in suites], ["301"])

        search_10 = self.room_service.list_rooms(search="10")
        self.assertEqual([r.room_number for r in search_10], ["101", "102"])

    def test_update_room_and_safe_deletion(self) -> None:
        room = self.room_service.create_room("401", "Double", 2, 140.0)
        updated = self.room_service.update_room(
            room.id,  # type: ignore[arg-type]
            "401A",
            "Suite",
            3,
            195.0,
            "Maintenance",
        )
        self.assertEqual(updated.room_number, "401A")
        self.assertEqual(updated.room_type, "Suite")
        self.assertEqual(updated.status, "Maintenance")

        # Safe deletion succeeds when no reservations reference the room
        self.room_service.delete_room(room.id)  # type: ignore[arg-type]
        self.assertEqual(self.room_service.list_rooms(), [])

    def test_cannot_delete_room_with_reservations(self) -> None:
        room = self.room_service.create_room("501", "Single", 1, 95.0)
        guest = self.guest_service.create_guest("Alice Carter", email="alice@example.com")
        self.reservation_service.create_reservation(
            guest_id=guest.id,  # type: ignore[arg-type]
            room_id=room.id,  # type: ignore[arg-type]
            check_in_date="2026-12-10",
            check_out_date="2026-12-12",
            number_of_guests=1,
        )
        with self.assertRaises(ValueError):
            self.room_service.delete_room(room.id)  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
