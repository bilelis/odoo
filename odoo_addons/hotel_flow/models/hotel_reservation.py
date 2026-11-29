from datetime import timedelta

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


BLOCKING_STATUSES = ('pending', 'confirmed', 'checked_in')


class HotelReservation(models.Model):
    _name = 'hotel.reservation'
    _description = 'Hotel Reservation'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'check_in_date desc, id desc'

    name = fields.Char(
        string='Reservation Reference',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('New'),
        index=True,
    )
    guest_id = fields.Many2one(
        'hotel.guest',
        string='Guest',
        required=True,
        ondelete='restrict',
        tracking=True,
        index=True,
    )
    room_id = fields.Many2one(
        'hotel.room',
        string='Room',
        required=True,
        ondelete='restrict',
        tracking=True,
        index=True,
    )
    check_in_date = fields.Date(
        string='Check-In Date',
        required=True,
        default=fields.Date.context_today,
        tracking=True,
        index=True,
    )
    check_out_date = fields.Date(
        string='Check-Out Date',
        required=True,
        default=lambda self: fields.Date.context_today(self) + timedelta(days=1),
        tracking=True,
        index=True,
    )
    number_of_guests = fields.Integer(
        string='Number of Guests',
        required=True,
        default=1,
        tracking=True,
    )
    company_id = fields.Many2one(
        'res.company',
        string='Company',
        required=True,
        default=lambda self: self.env.company,
    )
    currency_id = fields.Many2one(
        'res.currency',
        string='Currency',
        related='company_id.currency_id',
        store=True,
        readonly=True,
    )
    price_per_night = fields.Monetary(
        string='Booked Price / Night',
        currency_field='currency_id',
        required=True,
        tracking=True,
        help='Room price saved at booking time. Subsequent room rate edits do not alter this reservation.',
    )
    total_nights = fields.Integer(
        string='Total Nights',
        compute='_compute_totals',
        store=True,
    )
    total_price = fields.Monetary(
        string='Total Price',
        currency_field='currency_id',
        compute='_compute_totals',
        store=True,
    )
    status = fields.Selection(
        selection=[
            ('pending', 'Pending'),
            ('confirmed', 'Confirmed'),
            ('checked_in', 'Checked In'),
            ('completed', 'Completed'),
            ('cancelled', 'Cancelled'),
        ],
        string='Status',
        required=True,
        default='pending',
        tracking=True,
        index=True,
    )

    _ref_uniq = models.Constraint(
        'UNIQUE(name)',
        'Reservation reference must be unique.',
    )
    _dates_check = models.Constraint(
        'CHECK(check_out_date > check_in_date)',
        'Check-out date must be later than check-in date.',
    )
    _guests_positive = models.Constraint(
        'CHECK(number_of_guests > 0)',
        'Number of guests must be greater than zero.',
    )
    _price_non_negative = models.Constraint(
        'CHECK(price_per_night >= 0)',
        'Price per night cannot be negative.',
    )

    @api.depends('check_in_date', 'check_out_date', 'price_per_night')
    def _compute_totals(self):
        for res in self:
            if res.check_in_date and res.check_out_date and res.check_out_date > res.check_in_date:
                nights = (res.check_out_date - res.check_in_date).days
            else:
                nights = 0
            res.total_nights = nights
            res.total_price = nights * (res.price_per_night or 0.0)

    @api.onchange('room_id')
    def _onchange_room_id(self):
        if self.room_id:
            self.price_per_night = self.room_id.price_per_night

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            cin = vals.get('check_in_date')
            cout = vals.get('check_out_date')
            if cin and cout and fields.Date.to_date(cout) <= fields.Date.to_date(cin):
                raise ValidationError(_('Check-out date must be later than check-in date.'))
            if 'number_of_guests' in vals and vals['number_of_guests'] <= 0:
                raise ValidationError(_('Number of guests must be greater than zero.'))
            if 'price_per_night' in vals and vals['price_per_night'] < 0:
                raise ValidationError(_('Price per night cannot be negative.'))

            if vals.get('name', _('New')) == _('New'):
                vals['name'] = (
                    self.env['ir.sequence'].next_by_code('hotel.reservation')
                    or _('New')
                )
            if 'price_per_night' not in vals and vals.get('room_id'):
                room = self.env['hotel.room'].browse(vals['room_id'])
                vals['price_per_night'] = room.price_per_night
        return super().create(vals_list)

    def write(self, vals):
        if 'number_of_guests' in vals and vals['number_of_guests'] <= 0:
            raise ValidationError(_('Number of guests must be greater than zero.'))
        if 'price_per_night' in vals and vals['price_per_night'] < 0:
            raise ValidationError(_('Price per night cannot be negative.'))

        for res in self:
            new_cin = fields.Date.to_date(vals.get('check_in_date', res.check_in_date))
            new_cout = fields.Date.to_date(vals.get('check_out_date', res.check_out_date))
            if new_cin and new_cout and new_cout <= new_cin:
                raise ValidationError(_('Check-out date must be later than check-in date.'))
            if res.status in ('completed', 'cancelled') and any(
                key in vals
                for key in ('guest_id', 'room_id', 'check_in_date', 'check_out_date', 'number_of_guests', 'price_per_night')
            ):
                raise UserError(
                    _('Cannot modify a %s reservation.', dict(self._fields['status'].selection)[res.status])
                )
            if res.status == 'checked_in' and (
                ('guest_id' in vals and vals['guest_id'] != res.guest_id.id)
                or ('room_id' in vals and vals['room_id'] != res.room_id.id)
                or ('check_in_date' in vals and str(vals['check_in_date']) != str(res.check_in_date))
            ):
                raise UserError(
                    _('Cannot change guest, room, or check-in date after check-in.')
                )

        if 'room_id' in vals and 'price_per_night' not in vals:
            room = self.env['hotel.room'].browse(vals['room_id'])
            for res in self:
                if res.room_id.id != room.id:
                    res_vals = dict(vals, price_per_night=room.price_per_night)
                    super(HotelReservation, res).write(res_vals)
                else:
                    super(HotelReservation, res).write(vals)
            return True

        return super().write(vals)

    def _lock_room_row(self, room_id):
        """Acquire a PostgreSQL row lock on the room to prevent concurrent double-booking."""
        self.env.cr.execute(
            'SELECT id FROM hotel_room WHERE id = %s FOR UPDATE;',
            (room_id,),
        )

    def _check_availability_for_record(self):
        self.ensure_one()
        if self.status not in BLOCKING_STATUSES:
            return
        self._lock_room_row(self.room_id.id)
        if self.room_id.status == 'maintenance':
            raise ValidationError(
                _(
                    'Room %s is under Maintenance and cannot be booked.',
                    self.room_id.room_number,
                )
            )
        conflict = self.search([
            ('id', '!=', self.id),
            ('room_id', '=', self.room_id.id),
            ('status', 'in', BLOCKING_STATUSES),
            ('check_in_date', '<', self.check_out_date),
            ('check_out_date', '>', self.check_in_date),
        ], limit=1)
        if conflict:
            raise ValidationError(
                _(
                    'Room %(room)s is unavailable from %(cin)s to %(cout)s: conflicts with %(ref)s (%(c_in)s to %(c_out)s).',
                    room=self.room_id.room_number,
                    cin=self.check_in_date,
                    cout=self.check_out_date,
                    ref=conflict.name,
                    c_in=conflict.check_in_date,
                    c_out=conflict.check_out_date,
                )
            )

    @api.constrains('check_in_date', 'check_out_date')
    def _check_dates(self):
        for res in self:
            if not res.check_in_date or not res.check_out_date:
                raise ValidationError(_('Check-in and check-out dates are required.'))
            if res.check_out_date <= res.check_in_date:
                raise ValidationError(_('Check-out date must be later than check-in date.'))

    @api.constrains('room_id', 'number_of_guests')
    def _check_capacity(self):
        for res in self:
            if res.number_of_guests <= 0:
                raise ValidationError(_('Number of guests must be greater than zero.'))
            if res.room_id and res.number_of_guests > res.room_id.capacity:
                raise ValidationError(
                    _(
                        'Number of guests (%(guests)s) exceeds Room %(room)s capacity (%(cap)s).',
                        guests=res.number_of_guests,
                        room=res.room_id.room_number,
                        cap=res.room_id.capacity,
                    )
                )

    @api.constrains('room_id', 'check_in_date', 'check_out_date', 'status')
    def _check_no_overlapping_reservations(self):
        for res in self:
            res._check_availability_for_record()

    def action_confirm(self):
        for res in self:
            if res.status != 'pending':
                raise UserError(_('Only Pending reservations can be confirmed.'))
            res.write({'status': 'confirmed'})
            res._check_availability_for_record()

    def action_check_in(self):
        for res in self:
            if res.status != 'confirmed':
                raise UserError(_('Only Confirmed reservations can be checked in.'))
            res._lock_room_row(res.room_id.id)
            if res.room_id.status == 'maintenance':
                raise UserError(
                    _('Room %s is under Maintenance.', res.room_id.room_number)
                )
            if res.room_id.status == 'occupied':
                raise UserError(
                    _('Room %s is already Occupied.', res.room_id.room_number)
                )
            if res.room_id.housekeeping_state in ('dirty', 'cleaning'):
                raise UserError(
                    _(
                        'Room %s needs housekeeping before check-in. Mark the room Clean first.',
                        res.room_id.room_number,
                    )
                )
            res.write({'status': 'checked_in'})
            res.room_id.sudo().write({'status': 'occupied'})

    def action_check_out(self):
        for res in self:
            if res.status != 'checked_in':
                raise UserError(_('Only Checked In reservations can be checked out.'))
            res.write({'status': 'completed'})
            room_updates = {'housekeeping_state': 'dirty'}
            if res.room_id.status == 'occupied':
                room_updates['status'] = 'available'
            res.room_id.sudo().write(room_updates)

            existing_task = self.env['hotel.housekeeping'].sudo().search_count([
                ('room_id', '=', res.room_id.id),
                ('status', 'in', ('pending', 'in_progress')),
            ])
            if not existing_task:
                self.env['hotel.housekeeping'].sudo().create({
                    'room_id': res.room_id.id,
                    'reservation_id': res.id,
                    'task_type': 'checkout',
                    'scheduled_date': fields.Date.context_today(self),
                })

    def action_cancel(self):
        for res in self:
            if res.status not in ('pending', 'confirmed'):
                raise UserError(
                    _('Only Pending or Confirmed reservations can be cancelled.')
                )
            res.write({'status': 'cancelled'})

    @api.model
    def get_tape_chart_data(self, start_date_str=None, days=14, room_type='all', search=''):
        """Return rooms, reservations, calendar days, and live metrics for the Tape Chart."""
        today = fields.Date.context_today(self)
        days = max(7, min(int(days or 14), 31))
        start_date = (
            fields.Date.to_date(start_date_str)
            if start_date_str
            else today - timedelta(days=2)
        )
        end_date = start_date + timedelta(days=days)

        day_columns = []
        for offset in range(days):
            d = start_date + timedelta(days=offset)
            day_columns.append({
                'date': d.isoformat(),
                'day_num': d.strftime('%d'),
                'weekday': d.strftime('%a'),
                'month': d.strftime('%b'),
                'is_today': d == today,
                'is_weekend': d.weekday() >= 5,
            })

        room_domain = []
        if room_type in ('single', 'double', 'suite'):
            room_domain.append(('room_type', '=', room_type))

        all_rooms = self.env['hotel.room'].search(room_domain, order='room_number asc, id asc')
        reservations = self.search([
            ('room_id', 'in', all_rooms.ids),
            ('status', '!=', 'cancelled'),
            ('check_in_date', '<', end_date),
            ('check_out_date', '>', start_date),
        ], order='check_in_date asc, id asc')

        cleaned_search = (search or '').strip().lower()
        if cleaned_search:
            matching_room_ids = {
                r.room_id.id
                for r in reservations
                if cleaned_search in (r.name or '').lower()
                or cleaned_search in (r.guest_id.name or '').lower()
                or cleaned_search in (r.room_id.room_number or '').lower()
            }
            all_rooms = all_rooms.filtered(
                lambda rm: cleaned_search in (rm.room_number or '').lower()
                or rm.id in matching_room_ids
            )
            reservations = reservations.filtered(lambda r: r.room_id in all_rooms)

        room_type_labels = dict(self.env['hotel.room']._fields['room_type'].selection)
        room_status_labels = dict(self.env['hotel.room']._fields['status'].selection)
        hk_labels = dict(self.env['hotel.room']._fields['housekeeping_state'].selection)
        res_status_labels = dict(self._fields['status'].selection)

        rooms_payload = [
            {
                'id': rm.id,
                'room_number': rm.room_number,
                'room_type': rm.room_type,
                'room_type_label': room_type_labels.get(rm.room_type, rm.room_type),
                'capacity': rm.capacity,
                'price_per_night': rm.price_per_night,
                'status': rm.status,
                'status_label': room_status_labels.get(rm.status, rm.status),
                'housekeeping_state': rm.housekeeping_state,
                'housekeeping_label': hk_labels.get(rm.housekeeping_state, rm.housekeeping_state),
                'maintenance_count': rm.maintenance_count,
            }
            for rm in all_rooms
        ]

        reservations_payload = [
            {
                'id': r.id,
                'name': r.name,
                'guest_id': r.guest_id.id,
                'guest_name': r.guest_id.name,
                'guest_phone': r.guest_id.phone or '',
                'guest_email': r.guest_id.email or '',
                'guest_identity': r.guest_id.identity_number or '',
                'room_id': r.room_id.id,
                'room_number': r.room_id.room_number,
                'room_type_label': room_type_labels.get(r.room_id.room_type, ''),
                'check_in_date': r.check_in_date.isoformat(),
                'check_out_date': r.check_out_date.isoformat(),
                'number_of_guests': r.number_of_guests,
                'price_per_night': r.price_per_night,
                'total_nights': r.total_nights,
                'total_price': r.total_price,
                'status': r.status,
                'status_label': res_status_labels.get(r.status, r.status),
            }
            for r in reservations
        ]

        Room = self.env['hotel.room']
        total_rooms = Room.search_count([])
        occupied_rooms = Room.search_count([('status', '=', 'occupied')])
        available_rooms = Room.search_count([('status', '=', 'available')])
        maintenance_rooms = Room.search_count([('status', '=', 'maintenance')])
        sellable_rooms = max(total_rooms - maintenance_rooms, 0)
        occupancy_pct = round((occupied_rooms / sellable_rooms) * 100) if sellable_rooms else 0

        company = self.env.company
        currency = company.currency_id
        return {
            'hotel_name': f"{company.name or 'Conglmen'} Hotel",
            'today': today.isoformat(),
            'start_date': start_date.isoformat(),
            'end_date': end_date.isoformat(),
            'days': days,
            'day_columns': day_columns,
            'rooms': rooms_payload,
            'reservations': reservations_payload,
            'currency_name': currency.name or 'TND',
            'currency_symbol': currency.symbol or 'DT',
            'decimal_places': currency.decimal_places if currency else 3,
            'metrics': {
                'total_rooms': total_rooms,
                'available_rooms': available_rooms,
                'occupied_rooms': occupied_rooms,
                'maintenance_rooms': maintenance_rooms,
                'dirty_rooms': Room.search_count([
                    ('housekeeping_state', 'in', ('dirty', 'cleaning')),
                ]),
                'open_maintenance': self.env['hotel.maintenance'].search_count([
                    ('status', 'in', ('reported', 'in_progress')),
                ]),
                'occupancy_pct': occupancy_pct,
                'arrivals_today': self.search_count([
                    ('check_in_date', '=', today),
                    ('status', '!=', 'cancelled'),
                ]),
                'departures_today': self.search_count([
                    ('check_out_date', '=', today),
                    ('status', '!=', 'cancelled'),
                ]),
            },
        }

    @api.model
    def move_or_resize_reservation(self, reservation_id, room_id, check_in_date):
        """Move a Pending or Confirmed reservation to a new room and/or check-in date."""
        res = self.browse(reservation_id)
        if not res.exists():
            raise UserError(_('Reservation not found.'))
        if res.status not in ('pending', 'confirmed'):
            raise UserError(
                _('Only Pending or Confirmed bookings can be dragged on the Tape Chart.')
            )

        new_cin = fields.Date.to_date(check_in_date)
        nights = max(res.total_nights or 1, 1)
        new_cout = new_cin + timedelta(days=nights)

        res.write({
            'room_id': int(room_id),
            'check_in_date': new_cin,
            'check_out_date': new_cout,
        })
        return {
            'id': res.id,
            'name': res.name,
            'room_number': res.room_id.room_number,
            'check_in_date': res.check_in_date.isoformat(),
            'check_out_date': res.check_out_date.isoformat(),
        }
