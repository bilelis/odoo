from odoo import _, api, fields, models
from odoo.exceptions import UserError


class HotelHousekeeping(models.Model):
    _name = 'hotel.housekeeping'
    _description = 'Hotel Housekeeping Task'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'priority desc, scheduled_date asc, id desc'

    name = fields.Char(
        string='Task Reference',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('New'),
        index=True,
    )
    room_id = fields.Many2one(
        'hotel.room',
        string='Room',
        required=True,
        ondelete='cascade',
        tracking=True,
        index=True,
    )
    reservation_id = fields.Many2one(
        'hotel.reservation',
        string='Source Reservation',
        ondelete='set null',
        readonly=True,
    )
    task_type = fields.Selection(
        selection=[
            ('checkout', 'Checkout Cleaning'),
            ('stayover', 'Daily Refresh'),
            ('deep_clean', 'Deep Cleaning'),
            ('inspection', 'Supervisor Inspection'),
        ],
        string='Task Type',
        required=True,
        default='checkout',
        tracking=True,
    )
    scheduled_date = fields.Date(
        string='Scheduled Date',
        required=True,
        default=fields.Date.context_today,
        tracking=True,
        index=True,
    )
    assigned_to_id = fields.Many2one(
        'res.users',
        string='Assigned Staff',
        tracking=True,
    )
    priority = fields.Selection(
        selection=[
            ('0', 'Normal'),
            ('1', 'Urgent / Arrival Today'),
        ],
        string='Priority',
        default='0',
        tracking=True,
    )
    status = fields.Selection(
        selection=[
            ('pending', 'To Clean'),
            ('in_progress', 'Cleaning'),
            ('done', 'Clean'),
            ('inspected', 'Inspected'),
        ],
        string='Status',
        required=True,
        default='pending',
        tracking=True,
        index=True,
    )
    notes = fields.Text(string='Housekeeping Notes')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = (
                    self.env['ir.sequence'].next_by_code('hotel.housekeeping')
                    or _('New')
                )
        records = super().create(vals_list)
        for rec in records:
            if rec.status == 'pending' and rec.room_id.housekeeping_state in ('clean', 'inspected'):
                rec.room_id.sudo().write({'housekeeping_state': 'dirty'})
        return records

    def action_start(self):
        for task in self:
            if task.status != 'pending':
                raise UserError(_('Only pending tasks can be started.'))
            task.write({'status': 'in_progress'})
            task.room_id.sudo().write({'housekeeping_state': 'cleaning'})

    def action_mark_clean(self):
        for task in self:
            if task.status not in ('pending', 'in_progress'):
                raise UserError(_('Task is already completed.'))
            task.write({'status': 'done'})
            other_open = self.search_count([
                ('id', '!=', task.id),
                ('room_id', '=', task.room_id.id),
                ('status', 'in', ('pending', 'in_progress')),
            ])
            if not other_open:
                task.room_id.sudo().write({'housekeeping_state': 'clean'})

    def action_inspect(self):
        for task in self:
            if task.status != 'done':
                raise UserError(_('Mark the room Clean before inspecting.'))
            task.write({'status': 'inspected'})
            other_open = self.search_count([
                ('id', '!=', task.id),
                ('room_id', '=', task.room_id.id),
                ('status', 'in', ('pending', 'in_progress')),
            ])
            if not other_open:
                task.room_id.sudo().write({'housekeeping_state': 'inspected'})

    def action_reopen(self):
        for task in self:
            task.write({'status': 'pending'})
            task.room_id.sudo().write({'housekeeping_state': 'dirty'})
