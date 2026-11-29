from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class HotelMaintenance(models.Model):
    _name = 'hotel.maintenance'
    _description = 'Hotel Room Maintenance Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'priority desc, request_date desc, id desc'

    name = fields.Char(
        string='Ticket Reference',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('New'),
        index=True,
    )
    title = fields.Char(string='Issue Summary', required=True, tracking=True)
    room_id = fields.Many2one(
        'hotel.room',
        string='Room',
        required=True,
        ondelete='cascade',
        tracking=True,
        index=True,
    )
    category = fields.Selection(
        selection=[
            ('plumbing', 'Plumbing'),
            ('electrical', 'Electrical'),
            ('hvac', 'HVAC / Air Conditioning'),
            ('furniture', 'Furniture & Fixtures'),
            ('other', 'General Repair'),
        ],
        string='Category',
        required=True,
        default='other',
        tracking=True,
    )
    priority = fields.Selection(
        selection=[
            ('0', 'Low'),
            ('1', 'Medium'),
            ('2', 'High / Out of Order'),
        ],
        string='Priority',
        default='1',
        tracking=True,
    )
    request_date = fields.Date(
        string='Reported Date',
        required=True,
        default=fields.Date.context_today,
        tracking=True,
    )
    resolved_date = fields.Date(string='Resolved Date', readonly=True, tracking=True)
    assigned_to_id = fields.Many2one(
        'res.users',
        string='Assigned Technician',
        tracking=True,
    )
    block_room = fields.Boolean(
        string='Block Room (Out of Order)',
        default=True,
        tracking=True,
        help='Set room status to Maintenance while this issue remains open.',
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
    estimated_cost = fields.Monetary(
        string='Repair Cost',
        currency_field='currency_id',
        default=0.0,
        tracking=True,
    )
    status = fields.Selection(
        selection=[
            ('reported', 'Reported'),
            ('in_progress', 'In Repair'),
            ('resolved', 'Resolved'),
            ('cancelled', 'Cancelled'),
        ],
        string='Status',
        required=True,
        default='reported',
        tracking=True,
        index=True,
    )
    description = fields.Text(string='Issue Details')

    _cost_non_negative = models.Constraint(
        'CHECK(estimated_cost >= 0)',
        'Repair cost cannot be negative.',
    )

    def _sync_room_maintenance_block(self):
        for req in self:
            if req.status in ('reported', 'in_progress') and req.block_room:
                if req.room_id.status == 'occupied':
                    raise UserError(
                        _(
                            'Room %s is currently Occupied. Uncheck "Block Room" for non-blocking repairs or check out the guest first.',
                            req.room_id.room_number,
                        )
                    )
                if req.room_id.status != 'maintenance':
                    req.room_id.sudo().write({'status': 'maintenance'})
            elif req.status in ('resolved', 'cancelled') or not req.block_room:
                other_blocking = self.search_count([
                    ('id', '!=', req.id),
                    ('room_id', '=', req.room_id.id),
                    ('block_room', '=', True),
                    ('status', 'in', ('reported', 'in_progress')),
                ])
                if not other_blocking and req.room_id.status == 'maintenance':
                    req.room_id.sudo().write({'status': 'available'})

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if 'estimated_cost' in vals and vals['estimated_cost'] < 0:
                raise ValidationError(self.env._('Repair cost cannot be negative.'))
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = (
                    self.env['ir.sequence'].next_by_code('hotel.maintenance')
                    or _('New')
                )
        records = super().create(vals_list)
        records._sync_room_maintenance_block()
        return records

    def write(self, vals):
        if 'estimated_cost' in vals and vals['estimated_cost'] < 0:
            raise ValidationError(self.env._('Repair cost cannot be negative.'))
        res = super().write(vals)
        if any(k in vals for k in ('block_room', 'status', 'room_id')):
            self._sync_room_maintenance_block()
        return res

    def action_start_repair(self):
        for req in self:
            if req.status != 'reported':
                raise UserError(_('Only Reported tickets can be moved to In Repair.'))
            req.write({'status': 'in_progress'})

    def action_resolve(self):
        today = fields.Date.context_today(self)
        for req in self:
            if req.status not in ('reported', 'in_progress'):
                raise UserError(_('Only open maintenance tickets can be resolved.'))
            req.write({
                'status': 'resolved',
                'resolved_date': today,
            })

    def action_cancel(self):
        for req in self:
            if req.status not in ('reported', 'in_progress'):
                raise UserError(_('Only open maintenance tickets can be cancelled.'))
            req.write({'status': 'cancelled'})
