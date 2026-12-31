

from odoo import models, fields, api
from odoo.exceptions import ValidationError
from odoo.orm.decorators import readonly


class BookingRequest(models.Model):
    _name = "booking.request"
    _description = 'Booking Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # user_id=fields.Many2one('res.users')
    name = fields.Char(readonly=1, default='New', copy=False)
    order_data = fields.Date(tracking=1)
    loading_date = fields.Datetime(tracking=1)
    customer_id = fields.Many2one('res.partner')
    payment_terms_id = fields.Many2one('account.payment.term', tracking=1)
    payment_terms = fields.Char()
    status = fields.Selection([('draft', 'Draft'),
                               ('in_progress', 'In_Progress'),
                               ('sales_order', 'Sales Order')], default="draft")

    lines_ids = fields.One2many('booking.request.line', 'booking_request_id')
    so_reference_id = fields.Many2one('sale.order', readonly=True)
    sale_order_name = fields.Many2one('sale.order')
    from_port = fields.Many2one('logistic.port')
    to_port = fields.Many2one('logistic.port')
    shipment_date = fields.Date()
    transit_days = fields.Integer(compute='_compute_transit_days')
    tag = fields.Many2many('crm.tag')
    country = fields.Many2one('res.country')

    incotemrs = fields.Char()
    estimated_time_siling = fields.Date()
    estimated_arrival_date = fields.Date()
    transit_time_days = fields.Integer()
    free_time_days = fields.Float()
    loading_port = fields.Many2one('logistic.port')
    port_of_discharge = fields.Many2one('logistic.port')
    F_F = fields.Many2one('res.partner')
    srvice_provider = fields.Many2one('res.partner')
    customs_broker = fields.Many2one('res.partner')
    container_line_ids = fields.One2many('container.line', 'booking_request2_id')
    loading_request_ids = fields.One2many('loading.request', 'booking_request_id')


    @api.model
    def create(self, vals_list):
        res = super(BookingRequest, self).create(vals_list)
        if res.name == 'New':
            res.name = self.env['ir.sequence'].next_by_code('booking_request_seq')
        return res

    def action_quotation(self):
        for rec in self:
            rec.status = 'draft'

    def action_quotation_sent(self):
        for rec in self:
            rec.status = 'in_progress'

    def action_sales_order(self):
        for rec in self:
            rec.status = 'sales_order'
            for line in rec.lines_ids:
                self.env['loading.request'].create({
                    'so_reference_id': rec.so_reference_id.id,
                    'container_name': line.container_number.container_name,
                    'b_l_number': line.b_l_number,
                    'loading_date': rec.loading_date,
                    'booking_request_id': rec.id,
                    'loading_line_ids': [(0, 0, {
                        'product_id': line.product_id.id,
                    })],
                                                       })

    @api.constrains('shipment_date', 'order_data')
    def check_shipment_date(self):
        for rec in self:
            if rec.shipment_date and rec.order_data:
                if rec.shipment_date < rec.order_data:
                    raise ValidationError('تاريخ الشحن لا يمكن أن يكون قبل تاريخ الطلب')

    @api.depends('order_data', 'shipment_date')
    def _compute_transit_days(self):
        for rec in self:
            if rec.shipment_date and rec.order_data:
                rec.transit_days = (rec.shipment_date - rec.order_data).days

            else:
                rec.transit_days = 0

    def action_loading_request_bottom(self):
        action = self.env['ir.actions.actions']._for_xml_id('logistic.loading_request_action')
        view_id = self.env.ref('logistic.loading_request_view_form').id
        action['res_id'] = self.loading_request_ids[0].id
        action['views'] = [[view_id, 'form']]
        return action
