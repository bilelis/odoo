import re

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

_EMAIL_PATTERN = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')


class HotelGuest(models.Model):
    _name = 'hotel.guest'
    _description = 'Hotel Guest'
    _order = 'name asc, id asc'

    name = fields.Char(string='Full Name', required=True, index=True)
    email = fields.Char(string='Email')
    phone = fields.Char(string='Phone')
    identity_number = fields.Char(string='Identity Number', index=True)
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
    reservation_ids = fields.One2many(
        'hotel.reservation',
        'guest_id',
        string='Reservation History',
    )
    reservation_count = fields.Integer(
        string='Stays',
        compute='_compute_guest_metrics',
    )
    total_spent = fields.Monetary(
        string='Total Revenue',
        currency_field='currency_id',
        compute='_compute_guest_metrics',
    )

    @api.depends('reservation_ids.status', 'reservation_ids.total_price')
    def _compute_guest_metrics(self):
        for guest in self:
            valid_stays = guest.reservation_ids.filtered(
                lambda r: r.status != 'cancelled'
            )
            guest.reservation_count = len(guest.reservation_ids)
            guest.total_spent = sum(valid_stays.mapped('total_price'))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name'):
                vals['name'] = vals['name'].strip()
            if vals.get('email'):
                vals['email'] = vals['email'].strip()
        return super().create(vals_list)

    def write(self, vals):
        if vals.get('name'):
            vals['name'] = vals['name'].strip()
        if vals.get('email'):
            vals['email'] = vals['email'].strip()
        return super().write(vals)

    @api.constrains('name', 'email')
    def _check_guest_fields(self):
        for guest in self:
            if not guest.name or not guest.name.strip():
                raise ValidationError(_('Guest full name is required.'))
            if guest.email and not _EMAIL_PATTERN.fullmatch(guest.email.strip()):
                raise ValidationError(_('Please enter a valid email address.'))

    def action_view_reservations(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('%s — Reservation History', self.name),
            'res_model': 'hotel.reservation',
            'view_mode': 'list,kanban,form',
            'domain': [('guest_id', '=', self.id)],
            'context': {'default_guest_id': self.id},
        }
