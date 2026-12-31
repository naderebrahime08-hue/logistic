from odoo import models,fields

class ContainerCheckUpLineAfter(models.Model):
    _name = 'container.checkup.line'
    _description = 'Container Checkup Line'

    name = fields.Char()
    check = fields.Boolean()
    container_line_id=fields.Many2one('loading.request')






class ContainerChecklineBefore(models.Model):
    _name = 'container.checkup.line.before'
    _description = 'Container Checkup Line Before'

    name =fields.Char()
    check=fields.Boolean()
    container_line_before_id=fields.Many2one('loading.request')