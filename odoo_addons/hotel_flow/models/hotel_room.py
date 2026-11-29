from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class HotelRoom(models.Model):
    _name = 'hotel.room'
    _description = 'Hotel Room'
    _order = 'room_number asc, id asc'

    room_number = fields.Char(string='Room Number', required=True, index=True)
    room_type = fields.Selection(
        selection=[
            ('single', 'Single'),
            ('double', 'Double'),
            ('suite', 'Suite'),
        ],
        string='Room Type',
        required=True,
        default='single',
    )
    capacity = fields.Integer(string='Capacity', required=True, default=1)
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
        string='Price / Night',
        currency_field='currency_id',
        required=True,
        default=140.0,
    )
    status = fields.Selection(
        selection=[
            ('available', 'Available'),
            ('occupied', 'Occupied'),
            ('maintenance', 'Maintenance'),
        ],
        string='Occupancy Status',
        required=True,
        default='available',
        index=True,
    )
    housekeeping_state = fields.Selection(
        selection=[
            ('clean', 'Clean & Ready'),
            ('dirty', 'Dirty / To Clean'),
            ('cleaning', 'Cleaning'),
            ('inspected', 'Inspected'),
        ],
        string='Housekeeping',
        required=True,
        default='clean',
        index=True,
    )
    reservation_ids = fields.One2many(
        'hotel.reservation',
        'room_id',
        string='Reservations',
    )
    housekeeping_ids = fields.One2many(
        'hotel.housekeeping',
        'room_id',
        string='Housekeeping Tasks',
    )
    maintenance_ids = fields.One2many(
        'hotel.maintenance',
        'room_id',
        string='Maintenance Tickets',
    )
    reservation_count = fields.Integer(
        string='Reservation Count',
        compute='_compute_counts',
    )
    housekeeping_count = fields.Integer(
        string='Open Cleaning',
        compute='_compute_counts',
    )
    maintenance_count = fields.Integer(
        string='Open Maintenance',
        compute='_compute_counts',
    )

    _room_number_uniq = models.Constraint(
        'UNIQUE(room_number)',
        'Room number must be unique.',
    )
    _capacity_positive = models.Constraint(
        'CHECK(capacity > 0)',
        'Room capacity must be greater than zero.',
    )
    _price_non_negative = models.Constraint(
        'CHECK(price_per_night >= 0)',
        'Price per night cannot be negative.',
    )

    @api.depends('room_number', 'room_type')
    def _compute_display_name(self):
        type_labels = dict(self._fields['room_type'].selection)
        for room in self:
            if room.room_number:
                label = type_labels.get(room.room_type, '')
                room.display_name = (
                    f"Room {room.room_number} ({label})" if label else room.room_number
                )
            else:
                room.display_name = _('New Room')

    @api.depends('reservation_ids', 'housekeeping_ids.status', 'maintenance_ids.status')
    def _compute_counts(self):
        res_counts = dict(
            self.env['hotel.reservation']._read_group(
                [('room_id', 'in', self.ids)],
                ['room_id'],
                ['__count'],
            )
        )
        hk_counts = dict(
            self.env['hotel.housekeeping']._read_group(
                [('room_id', 'in', self.ids), ('status', 'in', ('pending', 'in_progress'))],
                ['room_id'],
                ['__count'],
            )
        )
        mt_counts = dict(
            self.env['hotel.maintenance']._read_group(
                [('room_id', 'in', self.ids), ('status', 'in', ('reported', 'in_progress'))],
                ['room_id'],
                ['__count'],
            )
        )
        for room in self:
            room.reservation_count = res_counts.get(room, 0)
            room.housekeeping_count = hk_counts.get(room, 0)
            room.maintenance_count = mt_counts.get(room, 0)

    def _validate_room_vals(self, vals):
        if 'room_number' in vals:
            cleaned = (vals['room_number'] or '').strip()
            if not cleaned:
                raise ValidationError(self.env._('Room number is required.'))
            vals['room_number'] = cleaned
        if 'capacity' in vals and vals['capacity'] <= 0:
            raise ValidationError(self.env._('Room capacity must be greater than zero.'))
        if 'price_per_night' in vals and vals['price_per_night'] < 0:
            raise ValidationError(self.env._('Price per night cannot be negative.'))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            self._validate_room_vals(vals)
        return super().create(vals_list)

    def write(self, vals):
        self._validate_room_vals(vals)
        return super().write(vals)

    @api.constrains('room_number', 'capacity', 'price_per_night', 'status')
    def _check_room_integrity(self):
        for room in self:
            if not room.room_number or not room.room_number.strip():
                raise ValidationError(_('Room number is required.'))
            if room.capacity <= 0:
                raise ValidationError(_('Room capacity must be greater than zero.'))
            if room.price_per_night < 0:
                raise ValidationError(_('Price per night cannot be negative.'))

            if room.status != 'occupied':
                checked_in = self.env['hotel.reservation'].search_count([
                    ('room_id', '=', room.id),
                    ('status', '=', 'checked_in'),
                ])
                if checked_in:
                    raise ValidationError(
                        _(
                            'Room %s cannot leave Occupied status while a guest is checked in.',
                            room.room_number,
                        )
                    )

            over_capacity = self.env['hotel.reservation'].search([
                ('room_id', '=', room.id),
                ('status', 'in', ('pending', 'confirmed', 'checked_in')),
                ('number_of_guests', '>', room.capacity),
            ], limit=1)
            if over_capacity:
                raise ValidationError(
                    _(
                        'Room %(room)s capacity cannot be below %(guests)s because active reservation %(ref)s requires it.',
                        room=room.room_number,
                        guests=over_capacity.number_of_guests,
                        ref=over_capacity.name,
                    )
                )

    @api.ondelete(at_uninstall=False)
    def _prevent_delete_with_reservations(self):
        for room in self:
            if room.reservation_ids:
                raise UserError(
                    _(
                        'Cannot delete Room %s because it has existing reservation records.',
                        room.room_number,
                    )
                )

    def action_mark_clean(self):
        for room in self:
            room.sudo().write({'housekeeping_state': 'clean'})
            open_tasks = self.env['hotel.housekeeping'].sudo().search([
                ('room_id', '=', room.id),
                ('status', 'in', ('pending', 'in_progress')),
            ])
            if open_tasks:
                open_tasks.write({'status': 'done'})

    def action_mark_dirty(self):
        for room in self:
            room.sudo().write({'housekeeping_state': 'dirty'})
            existing = self.env['hotel.housekeeping'].sudo().search_count([
                ('room_id', '=', room.id),
                ('status', 'in', ('pending', 'in_progress')),
            ])
            if not existing:
                self.env['hotel.housekeeping'].sudo().create({
                    'room_id': room.id,
                    'task_type': 'checkout',
                })

    def action_view_reservations(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Room %s Reservations', self.room_number),
            'res_model': 'hotel.reservation',
            'view_mode': 'list,form',
            'domain': [('room_id', '=', self.id)],
            'context': {'default_room_id': self.id},
        }

    def action_view_housekeeping(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Room %s Housekeeping', self.room_number),
            'res_model': 'hotel.housekeeping',
            'view_mode': 'kanban,list,form',
            'domain': [('room_id', '=', self.id)],
            'context': {'default_room_id': self.id},
        }

    def action_view_maintenance(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Room %s Maintenance', self.room_number),
            'res_model': 'hotel.maintenance',
            'view_mode': 'kanban,list,form',
            'domain': [('room_id', '=', self.id)],
            'context': {'default_room_id': self.id},
        }
