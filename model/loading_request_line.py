from odoo import models,fields

class LoadingRequestLine(models.Model):
    _name = 'loading.request.line'
    _description = 'Loading Request'

    product_id=fields.Many2one('product.product')
    planned_qty=fields.Float(string='Planned QTY')
    uom_id=fields.Many2one('uom.uom' ,string='UOM')
    done_qty=fields.Float(string='Done QTY')
    gross_weight=fields.Float()
    net_weight=fields.Float()
    loading_request_line_id=fields.Many2one('loading.request')





