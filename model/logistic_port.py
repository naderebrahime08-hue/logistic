from odoo import models,fields


class LogisticPort(models.Model):
    _name = 'logistic.port'
    _description = 'Logistic Port'


    name=fields.Char()
    county_id=fields.Many2one('res.country')
