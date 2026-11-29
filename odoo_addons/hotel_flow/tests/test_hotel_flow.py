from datetime import date, timedelta

from odoo.exceptions import UserError, ValidationError
from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install', 'hotel_flow')
class TestHotelFlow(TransactionCase):
    """End-to-end tests for HotelFlow rooms, guests, reservations, and dashboard."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Room = cls.env['hotel.room']
        cls.Guest = cls.env['hotel.guest']
        cls.Reservation = cls.env['hotel.reservation']
        cls.Dashboard = cls.env['hotel.dashboard']

        cls.room_single = cls.Room.create({
            'room_number': 'T-101',
            'room_type': 'single',
            'capacity': 1,
            'price_per_night': 150.0,
        })
        cls.room_double = cls.Room.create({
            'room_number': 'T-201',
            'room_type': 'double',
            'capacity': 2,
            'price_per_night': 250.0,
        })
        cls.guest_1 = cls.Guest.create({
            'name': 'Test Guest One',
            'email': 'guest1@example.com',
            'phone': '+216 20 000 001',
            'identity_number': 'CIN-TEST-01',
        })
        cls.guest_2 = cls.Guest.create({
            'name': 'Test Guest Two',
            'email': 'guest2@example.com',
            'phone': '+216 20 000 002',
            'identity_number': 'CIN-TEST-02',
        })

    def test_01_room_validations_and_safe_delete(self):
        # Duplicate room number rejected
        with self.assertRaises(Exception):
            with self.env.cr.savepoint():
                self.Room.create({
                    'room_number': 'T-101',
                    'room_type': 'double',
                    'capacity': 2,
                    'price_per_night': 200.0,
                })

        # Invalid capacity and negative price rejected
        with self.assertRaises(ValidationError):
            self.Room.create({
                'room_number': 'T-901',
                'room_type': 'single',
                'capacity': 0,
                'price_per_night': 100.0,
            })
        with self.assertRaises(ValidationError):
            self.Room.create({
                'room_number': 'T-902',
                'room_type': 'single',
                'capacity': 1,
                'price_per_night': -50.0,
            })

        # Unreferenced room can be deleted safely
        temp_room = self.Room.create({
            'room_number': 'T-999',
            'room_type': 'suite',
            'capacity': 4,
            'price_per_night': 450.0,
        })
        temp_room.unlink()
        self.assertFalse(temp_room.exists())

    def test_02_reservation_dates_capacity_and_calculations(self):
        today = date.today()
        # Check-out <= check-in rejected
        with self.assertRaises(ValidationError):
            self.Reservation.create({
                'guest_id': self.guest_1.id,
                'room_id': self.room_double.id,
                'check_in_date': today + timedelta(days=5),
                'check_out_date': today + timedelta(days=5),
                'number_of_guests': 1,
            })

        # Exceeding capacity rejected
        with self.assertRaises(ValidationError):
            self.Reservation.create({
                'guest_id': self.guest_1.id,
                'room_id': self.room_double.id,
                'check_in_date': today + timedelta(days=5),
                'check_out_date': today + timedelta(days=7),
                'number_of_guests': 3,
            })

        res = self.Reservation.create({
            'guest_id': self.guest_1.id,
            'room_id': self.room_double.id,
            'check_in_date': today + timedelta(days=10),
            'check_out_date': today + timedelta(days=14),
            'number_of_guests': 2,
        })
        self.assertTrue(res.name.startswith('HF/'))
        self.assertEqual(res.total_nights, 4)
        self.assertEqual(res.price_per_night, 250.0)
        self.assertEqual(res.total_price, 1000.0)

        # Room referenced by reservation cannot be deleted
        with self.assertRaises(UserError):
            self.room_double.unlink()

    def test_03_overlap_turnover_cancel_and_price_preservation(self):
        today = date.today()
        res_main = self.Reservation.create({
            'guest_id': self.guest_1.id,
            'room_id': self.room_single.id,
            'check_in_date': today + timedelta(days=10),
            'check_out_date': today + timedelta(days=15),
            'number_of_guests': 1,
        })
        res_main.action_confirm()

        # Overlapping booking must fail
        with self.assertRaises(ValidationError):
            self.Reservation.create({
                'guest_id': self.guest_2.id,
                'room_id': self.room_single.id,
                'check_in_date': today + timedelta(days=12),
                'check_out_date': today + timedelta(days=17),
                'number_of_guests': 1,
            })

        # Same-day turnover is allowed
        res_after = self.Reservation.create({
            'guest_id': self.guest_2.id,
            'room_id': self.room_single.id,
            'check_in_date': today + timedelta(days=15),
            'check_out_date': today + timedelta(days=18),
            'number_of_guests': 1,
        })
        self.assertEqual(res_after.total_nights, 3)

        # Changing room price later preserves originally booked rate
        self.room_single.write({'price_per_night': 300.0})
        self.assertEqual(res_main.price_per_night, 150.0)
        self.assertEqual(res_main.total_price, 750.0)

        # Cancelling frees the dates for a replacement reservation
        res_main.action_cancel()
        self.assertEqual(res_main.status, 'cancelled')
        res_replace = self.Reservation.create({
            'guest_id': self.guest_2.id,
            'room_id': self.room_single.id,
            'check_in_date': today + timedelta(days=10),
            'check_out_date': today + timedelta(days=15),
            'number_of_guests': 1,
        })
        self.assertEqual(res_replace.price_per_night, 300.0)

    def test_04_lifecycle_and_dashboard_metrics(self):
        today = date.today()
        res = self.Reservation.create({
            'guest_id': self.guest_1.id,
            'room_id': self.room_double.id,
            'check_in_date': today,
            'check_out_date': today + timedelta(days=2),
            'number_of_guests': 2,
        })
        res.action_confirm()
        res.action_check_in()
        self.assertEqual(res.status, 'checked_in')
        self.assertEqual(self.room_double.status, 'occupied')

        dash_vals = self.Dashboard._compute_dashboard_values()
        self.assertGreaterEqual(dash_vals['total_rooms'], 2)
        self.assertGreaterEqual(dash_vals['occupied_rooms'], 1)
        self.assertGreaterEqual(dash_vals['today_check_ins'], 1)

        res.action_check_out()
        self.assertEqual(res.status, 'completed')
        self.assertEqual(self.room_double.status, 'available')

    def test_05_tape_chart_data_and_drag_move(self):
        today = date.today()
        booking = self.Reservation.create({
            'guest_id': self.guest_1.id,
            'room_id': self.room_single.id,
            'check_in_date': today + timedelta(days=2),
            'check_out_date': today + timedelta(days=5),
            'number_of_guests': 1,
        })
        booking.action_confirm()

        # Blocking booking on room_double to test conflict rejection on drag
        self.Reservation.create({
            'guest_id': self.guest_2.id,
            'room_id': self.room_double.id,
            'check_in_date': today + timedelta(days=3),
            'check_out_date': today + timedelta(days=6),
            'number_of_guests': 2,
        }).action_confirm()

        payload = self.Reservation.get_tape_chart_data(
            start_date_str=today.isoformat(),
            days=14,
            room_type='all',
            search='',
        )
        self.assertEqual(payload['days'], 14)
        self.assertEqual(len(payload['day_columns']), 14)
        self.assertTrue(any(r['id'] == booking.id for r in payload['reservations']))

        # Dragging onto an overlapping range on room_double must fail
        with self.assertRaises(ValidationError):
            self.Reservation.move_or_resize_reservation(
                booking.id,
                self.room_double.id,
                (today + timedelta(days=2)).isoformat(),
            )

        # Dragging onto a free range on room_double must succeed and keep duration
        moved = self.Reservation.move_or_resize_reservation(
            booking.id,
            self.room_double.id,
            (today + timedelta(days=7)).isoformat(),
        )
        self.assertEqual(moved['room_number'], 'T-201')
        self.assertEqual(booking.total_nights, 3)
        self.assertEqual(booking.price_per_night, 250.0)

    def test_06_housekeeping_checkout_and_checkin_guard(self):
        today = date.today()
        Room = self.Room
        Housekeeping = self.env['hotel.housekeeping']

        hk_room = Room.create({
            'room_number': 'T-301',
            'room_type': 'single',
            'capacity': 1,
            'price_per_night': 180.0,
        })
        res1 = self.Reservation.create({
            'guest_id': self.guest_1.id,
            'room_id': hk_room.id,
            'check_in_date': today - timedelta(days=2),
            'check_out_date': today,
            'number_of_guests': 1,
        })
        res1.action_confirm()
        res1.action_check_in()
        res1.action_check_out()

        # Check-out must mark room Dirty and auto-create a pending Housekeeping task
        self.assertEqual(hk_room.status, 'available')
        self.assertEqual(hk_room.housekeeping_state, 'dirty')
        task = Housekeeping.search([('room_id', '=', hk_room.id), ('status', '=', 'pending')], limit=1)
        self.assertTrue(task)

        # Next guest cannot check in until room is cleaned
        res2 = self.Reservation.create({
            'guest_id': self.guest_2.id,
            'room_id': hk_room.id,
            'check_in_date': today,
            'check_out_date': today + timedelta(days=2),
            'number_of_guests': 1,
        })
        res2.action_confirm()
        with self.assertRaises(UserError):
            res2.action_check_in()

        task.action_start()
        self.assertEqual(hk_room.housekeeping_state, 'cleaning')
        task.action_mark_clean()
        self.assertEqual(hk_room.housekeeping_state, 'clean')

        res2.action_check_in()
        self.assertEqual(res2.status, 'checked_in')
        self.assertEqual(hk_room.status, 'occupied')

    def test_07_maintenance_blocking_and_cost(self):
        Maintenance = self.env['hotel.maintenance']
        maint_room = self.Room.create({
            'room_number': 'T-401',
            'room_type': 'suite',
            'capacity': 4,
            'price_per_night': 450.0,
        })

        with self.assertRaises(ValidationError):
            Maintenance.create({
                'title': 'Negative cost test',
                'room_id': maint_room.id,
                'estimated_cost': -20.0,
            })

        ticket = Maintenance.create({
            'title': 'AC Compressor Repair',
            'room_id': maint_room.id,
            'category': 'hvac',
            'priority': '2',
            'block_room': True,
            'estimated_cost': 220.0,
        })
        self.assertTrue(ticket.name.startswith('MT/'))
        self.assertEqual(maint_room.status, 'maintenance')

        # Resolving blocking ticket restores room back to available
        ticket.action_start_repair()
        ticket.action_resolve()
        self.assertEqual(ticket.status, 'resolved')
        self.assertEqual(maint_room.status, 'available')
