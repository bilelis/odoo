from odoo import _, api, fields, models


class HotelDashboard(models.TransientModel):
    _name = 'hotel.dashboard'
    _description = 'Conglmen Hotel Operational Dashboard'

    name = fields.Char(default='Conglmen Hotel — Front Desk', readonly=True)
    company_id = fields.Many2one(
        'res.company',
        default=lambda self: self.env.company,
        readonly=True,
    )
    currency_id = fields.Many2one(
        'res.currency',
        related='company_id.currency_id',
        readonly=True,
    )
    today_date = fields.Date(
        string='Today',
        default=fields.Date.context_today,
        readonly=True,
    )
    total_rooms = fields.Integer(string='Total Rooms', readonly=True)
    available_rooms = fields.Integer(string='Available Rooms', readonly=True)
    occupied_rooms = fields.Integer(string='Occupied Rooms', readonly=True)
    total_reservations = fields.Integer(string='Total Reservations', readonly=True)
    today_check_ins = fields.Integer(string="Today's Check-Ins", readonly=True)
    today_check_outs = fields.Integer(string="Today's Check-Outs", readonly=True)
    dirty_rooms = fields.Integer(string='Rooms To Clean', readonly=True)
    open_maintenance = fields.Integer(string='Open Maintenance', readonly=True)

    today_reservation_ids = fields.Many2many(
        'hotel.reservation',
        string="Today's Check-Ins & Check-Outs",
        readonly=True,
    )
    room_overview_ids = fields.Many2many(
        'hotel.room',
        string='Live Room Status',
        readonly=True,
    )
    open_housekeeping_ids = fields.Many2many(
        'hotel.housekeeping',
        string='Housekeeping Queue',
        readonly=True,
    )
    open_maintenance_ids = fields.Many2many(
        'hotel.maintenance',
        string='Maintenance Tickets',
        readonly=True,
    )

    @api.model
    def _compute_dashboard_values(self):
        today = fields.Date.context_today(self)
        Room = self.env['hotel.room']
        Reservation = self.env['hotel.reservation']
        Housekeeping = self.env['hotel.housekeeping']
        Maintenance = self.env['hotel.maintenance']
        company = self.env.company

        today_records = Reservation.search([
            ('status', '!=', 'cancelled'),
            '|',
            ('check_in_date', '=', today),
            ('check_out_date', '=', today),
        ], order='check_in_date asc, id desc')

        all_rooms = Room.search([], order='room_number asc, id asc')
        open_hk = Housekeeping.search([('status', 'in', ('pending', 'in_progress'))])
        open_mt = Maintenance.search([('status', 'in', ('reported', 'in_progress'))])

        return {
            'name': f"{company.name or 'Conglmen'} Hotel — Front Desk",
            'company_id': company.id,
            'today_date': today,
            'total_rooms': Room.search_count([]),
            'available_rooms': Room.search_count([('status', '=', 'available')]),
            'occupied_rooms': Room.search_count([('status', '=', 'occupied')]),
            'total_reservations': Reservation.search_count([]),
            'today_check_ins': Reservation.search_count([
                ('check_in_date', '=', today),
                ('status', '!=', 'cancelled'),
            ]),
            'today_check_outs': Reservation.search_count([
                ('check_out_date', '=', today),
                ('status', '!=', 'cancelled'),
            ]),
            'dirty_rooms': Room.search_count([
                ('housekeeping_state', 'in', ('dirty', 'cleaning')),
            ]),
            'open_maintenance': Maintenance.search_count([
                ('status', 'in', ('reported', 'in_progress')),
            ]),
            'today_reservation_ids': [(6, 0, today_records.ids)],
            'room_overview_ids': [(6, 0, all_rooms.ids)],
            'open_housekeeping_ids': [(6, 0, open_hk.ids)],
            'open_maintenance_ids': [(6, 0, open_mt.ids)],
        }

    @api.model
    def action_open_dashboard(self):
        dashboard = self.create(self._compute_dashboard_values())
        return {
            'type': 'ir.actions.act_window',
            'name': _('Conglmen Hotel — Dashboard'),
            'res_model': 'hotel.dashboard',
            'res_id': dashboard.id,
            'view_mode': 'form',
            'target': 'current',
        }

    def action_refresh_dashboard(self):
        self.ensure_one()
        self.write(self._compute_dashboard_values())
        return {
            'type': 'ir.actions.act_window',
            'name': _('Conglmen Hotel — Dashboard'),
            'res_model': 'hotel.dashboard',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'current',
        }

    def action_new_reservation(self):
        return {
            'type': 'ir.actions.act_window',
            'name': _('New Reservation'),
            'res_model': 'hotel.reservation',
            'view_mode': 'form',
            'target': 'current',
        }

    def action_open_tape_chart(self):
        return self.env.ref('hotel_flow.action_hotel_tape_chart').read()[0]

    def action_open_all_rooms(self):
        return {
            'type': 'ir.actions.act_window',
            'name': _('All Rooms'),
            'res_model': 'hotel.room',
            'view_mode': 'kanban,list,form',
        }

    def action_open_available_rooms(self):
        return {
            'type': 'ir.actions.act_window',
            'name': _('Available Rooms'),
            'res_model': 'hotel.room',
            'view_mode': 'kanban,list,form',
            'domain': [('status', '=', 'available')],
        }

    def action_open_occupied_rooms(self):
        return {
            'type': 'ir.actions.act_window',
            'name': _('Occupied Rooms'),
            'res_model': 'hotel.room',
            'view_mode': 'kanban,list,form',
            'domain': [('status', '=', 'occupied')],
        }

    def action_open_all_reservations(self):
        return {
            'type': 'ir.actions.act_window',
            'name': _('Reservations'),
            'res_model': 'hotel.reservation',
            'view_mode': 'list,kanban,calendar,pivot,graph,form',
        }

    def action_open_today_check_ins(self):
        today = fields.Date.context_today(self)
        return {
            'type': 'ir.actions.act_window',
            'name': _("Today's Check-Ins"),
            'res_model': 'hotel.reservation',
            'view_mode': 'list,kanban,form',
            'domain': [('check_in_date', '=', today), ('status', '!=', 'cancelled')],
        }

    def action_open_today_check_outs(self):
        today = fields.Date.context_today(self)
        return {
            'type': 'ir.actions.act_window',
            'name': _("Today's Check-Outs"),
            'res_model': 'hotel.reservation',
            'view_mode': 'list,kanban,form',
            'domain': [('check_out_date', '=', today), ('status', '!=', 'cancelled')],
        }

    def action_open_housekeeping(self):
        return {
            'type': 'ir.actions.act_window',
            'name': _('Housekeeping Tasks'),
            'res_model': 'hotel.housekeeping',
            'view_mode': 'kanban,list,form',
        }

    def action_open_maintenance(self):
        return {
            'type': 'ir.actions.act_window',
            'name': _('Maintenance Tickets'),
            'res_model': 'hotel.maintenance',
            'view_mode': 'kanban,list,form',
        }
