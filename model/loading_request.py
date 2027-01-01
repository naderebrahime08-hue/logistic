from odoo import models,fields,api
from odoo.exceptions import UserError
from odoo.cli.scaffold import env


class LoadingRequest(models.Model):
    _name = 'loading.request'
    _description = 'Loading Request'
    _inherit = ['mail.thread','mail.activity.mixin']

    name=fields.Char(default='New' ,readonly=1)
    container_name = fields.Char()
    b_l_number = fields.Char(string='B/L Number')
    loading_date = fields.Datetime()
    cutoff_date = fields.Date()
    created_on=fields.Datetime()
    booking_request_id=fields.Many2one('booking.request')
    so_reference_id=fields.Many2one('sale.order')
    picking_id=fields.Many2one('stock.picking')
    port_loading_id=fields.Many2one('logistic.port')
    port_discharge_id=fields.Many2one('logistic.port')
    final_destination_country_id=fields.Many2one('res.country')
    service_provider_id=fields.Many2one('res.partner')
    customs_broker_id=fields.Many2one('res.partner')
    container_arrival=fields.Date()
    loading_start = fields.Date()
    container_left = fields.Date()
    container_shipped = fields.Date()
    certificate_number = fields.Char()
    certificate_date = fields.Date()
    loading_line_ids = fields.One2many('loading.request.line', 'loading_request_line_id')
    status = fields.Selection([
        ('draft', 'Draft'),
        ('container_arrived', 'Container_Arrived'),
        ('quality_check', 'Quality_Check'),
        ('loading_in_progress', 'Loading_In_Progress'),
        ('done', 'Done'),
        ('arrived_to_port', 'Arrived To Port'),
        ('shipped', 'Shipped')
    ], default='draft')
    container_line_ids=fields.One2many('container.checkup.line' ,'container_line_id')
    container_line_before_ids=fields.One2many('container.checkup.line.before' ,'container_line_before_id')

    company_id=fields.Many2one('res.company')
    arrived_at_destination=fields.Boolean()
    telex_release=fields.Char()
    driver_name=fields.Char()
    add=fields.Binary(string='Add')
    shipping_line_ids=fields.One2many('shipping.costs.line' ,'loading_request2_id')
    costs_customs_ids=fields.One2many('costs.customs.line','loading_requests_id')
    vendor_bill_id=fields.Many2one('account.move', string='Vendor Bill', readonly=True, copy=False)


    def action_create_vendor_bill(self):
        self.ensure_one()
        if self.vendor_bill_id:
            raise UserError('A vendor bill is already created for this loading request.')
        if not self.service_provider_id:
            raise UserError('Set the Service Provider before creating the vendor bill.')
        lines = []
        for cost in self.shipping_line_ids:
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
            'partner_id': self.service_provider_id.id,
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

    def action_draft(self):
        for rec in self:
            rec.status='draft'

    def action_quality_check(self):
        for rec in self:
            rec.status='quality_check'

    def action_container_arrived(self):
        for rec in self:
            rec.status='container_arrived'


    def action_loading_in_progress(self):
        for rec in self:
            rec.status='loading_in_progress'

    def action_done(self):
        for rec in self:
            rec.status='done'

    def action_shipped(self):
        for rec in self:
            rec.status='shipped'

    def action_arrived_to_port(self):
        for rec in self:
            rec.status = 'arrived_to_port'

    @api.model_create_multi
    def create(self,vals_list):
        rec=super(LoadingRequest ,self).create(vals_list)
        if rec.name =='New':
            rec.name=self.env['ir.sequence'].next_by_code('loading_request_squance')
        return rec

    def action_view_ivoice(self):
        action=self.env['ir.actions.actions']._for_xml_id('')




