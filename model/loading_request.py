from odoo import models,fields,api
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

    company_id=fields.Many2one('res.partner')
    arrived_at_destination=fields.Boolean()
    telex_release=fields.Char()
    driver_name=fields.Char()
    add=fields.Binary(string='Add')
    shipping_line_ids=fields.One2many('shipping.costs.line' ,'loading_request2_id')
    costs_customs_ids=fields.One2many('costs.customs.line','loading_requests_id')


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

    # def action_vendor_bills(self):
    #     action=self.env['ir.actions.actions']._for_xml_id('')
    #     view_id=self.env.ref('')
    #     action['res_id']=self.




