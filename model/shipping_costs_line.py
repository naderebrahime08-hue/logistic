from odoo import models,fields,api


class ShippingCostsLine(models.Model):
    _name = 'shipping.costs.line'
    _description = 'Shipping Costs Line'

    products_id=fields.Many2one('product.template')
    quantity=fields.Float()
    unit_price=fields.Float()
    total_price=fields.Float(compute='_compute_total_price')
    loading_request2_id=fields.Many2one('loading.request')

    @api.depends('quantity','unit_price')
    def _compute_total_price(self):
        for rec in self:
            rec.total_price=rec.quantity * rec.unit_price
