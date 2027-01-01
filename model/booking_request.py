
from odoo import models, fields, api
from odoo.exceptions import ValidationError, UserError


class BookingRequest(models.Model):
    _name = "booking.request"
    _description = 'Booking Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # user_id=fields.Many2one('res.users')
    name = fields.Char(default='New', readonly=True, copy=False, tracking=True)
    order_date = fields.Date(tracking=1)
    loading_date = fields.Datetime(tracking=1)
    customer_id = fields.Many2one('res.partner', tracking=1, string='Customer')
    payment_terms_id = fields.Many2one('account.payment.term', string='Payment Term', tracking=True)
    payment_terms = fields.Char()
    status = fields.Selection([('draft', 'Draft'),
                               ('in_progress', 'In Progress'),
                               ('sales_order', 'Sale Order')], string='Status', default='draft', tracking=True,
                              copy=False)
    company_id=fields.Many2one('res.company' ,string='company' , required=True ,index=True,
                               default=lambda self:self.env.company)

    currency_id=fields.Many2one('res.currency', string='currency' ,required=True ,index=True,
                                default=lambda self:self.env.company.currency_id)

    lines_ids = fields.One2many('booking.request.line', 'booking_request_id' ,string='Order Lines')
    so_reference_id = fields.Many2one('sale.order', readonly=True)
    vendor_bill_id = fields.Many2one('account.move', string='Vendor Bill', readonly=True, copy=False)
    sale_order_name = fields.Many2one('sale.order')
    from_port = fields.Many2one('logistic.port' , string='From Port')
    to_port = fields.Many2one('logistic.port' , string='To Port')
    shipment_date = fields.Date()
    transit_days = fields.Integer(store=True)
    tag = fields.Many2many('crm.tag' ,string='Tags')
    country = fields.Many2one('res.country')
    amount=fields.Float(compute='_compute_amount')

    incotemrs = fields.Char()
    estimated_time_siling = fields.Date(string='Estimated Sailing Date')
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


    @api.model_create_multi
    def create(self, vals_list):
        res = super(BookingRequest, self).create(vals_list)
        if res.name == 'New':
            res.name = self.env['ir.sequence'].next_by_code('booking_request_seq')
        return res

    def action_quotation(self):
        self.write({'status':'draft'})

    def action_quotation_sent(self):
        self.write({'status': 'in_progress'})

    def action_sales_order(self):
       self.ensure_one()
       if self.status=='sales_order':
           raise UserError('Loading requests were already created for this booking request.')
       if not self.so_reference_id:
           raise UserError('Set the Sale Order before creating loading requests.')
       missing=self.lines_ids.filtered(lambda line:not line.container_number)
       if missing:
           raise UserError('Every line needs a container before you create loading requests.')
       loading_request=self.env['loading.request']
       for line in self.lines_ids:
          loading_request |=self.env['loading.request'].create({
              'booking_request_id':self.id,
              'so_reference_id':self.so_reference_id.id,
              'container_name':line.container_number.container_name,
              'b_l_number':line.b_l_number,
              'loading_date':self.loading_date,
              'cutoff_date': line.container_number.cutoff_date,
              'from_port':self.loading_port.id,
              'to_port':self.port_of_discharge.id,
              'final_destination_country_id': self.country.id,
              'service_provider_id': self.srvice_provider.id,
              'customs_broker_id': self.customs_broker.id,
              'company_id': self.company_id.id,
              'loading_line_ids':[(0,0,{
                  'product_id':line.product_id.id,
                  'planned_qty':line.quantity,
                  'net_weight': line.net_weight,
                  'gross_weight': line.gross_weight,
              })]

          })


    def action_create_vendor_bill(self):
        self.ensure_one()
        if self.vendor_bill_id:
            raise UserError('A vendor bill is already created for this booking request.')
        if not self.srvice_provider:
            raise UserError('Set the Service Provider before creating the vendor bill.')
        lines = []
        for loading in self.loading_request_ids:
            for cost in loading.shipping_line_ids:
                product = cost.products_id.product_variant_id
                if not product:
                    continue
                lines.append((0, 0, {
                    'product_id': product.id,
                    'name': product.display_name,
                    'quantity': cost.quantity,
                    'price_unit': cost.unit_price,
                    'tax_ids': [(6, 0, product.supplier_taxes_id.ids)],
                }))
        bill = self.env['account.move'].create({
            'move_type': 'in_invoice',
            'partner_id': self.srvice_provider.id,
            'invoice_date': fields.Date.context_today(self),
            'origin': self.name,
            'invoice_line_ids': lines,
        })
        self.vendor_bill_id = bill
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'res_id': bill.id,
            'view_mode': 'form',
            'target': 'current',
        }

    def action_view_vendor_bill(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'res_id': self.vendor_bill_id.id,
            'view_mode': 'form',
            'target': 'current',
        }

    @api.constrains('shipment_date', 'order_date')
    def check_shipment_date(self):
        for rec in self:
            if rec.shipment_date and rec.order_date:
                if rec.shipment_date < rec.order_date:
                    raise ValidationError('تاريخ الشحن لا يمكن أن يكون قبل تاريخ الطلب')


    def action_loading_request_bottom(self):
        action = self.env['ir.actions.actions']._for_xml_id('logistic_old.loading_request_action')
        view_id = self.env.ref('logistic_old.loading_request_view_form').id
        action['res_id'] = self.loading_request_ids[0].id
        action['views'] = [[view_id, 'form']]
        return action

    @api.depends('lines_ids.amount')
    def _compute_amount(self):
        for rec in self:
            rec.amount = sum(rec.lines_ids.mapped('amount'))
