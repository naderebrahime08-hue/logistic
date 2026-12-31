from odoo import models,fields


class ShippingLine(models.Model):
    _name = 'logistic.shipping.line'
    _description = 'Shipping Line'

    name = fields.Char(required=True)
