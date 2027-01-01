from odoo import models, fields, api


class SalesOrder(models.Model):
    _inherit = "sale.order"

    order_type = fields.Selection([
        ('local', 'Local'),
        ('logistic', 'Logistic'),
    ])
    port=fields.Many2one('logistic.port')
    conslngee_name=fields.Many2one('res.partner')
    address=fields.Char()
    loading_date=fields.Datetime()
    booking_request_ids=fields.One2many('booking.request' ,'so_reference_id')

    def action_confirm(self):
        data = super(SalesOrder, self).action_confirm()
        for rec in self:
            if rec.order_type != 'logistic':
                continue

            self.env['booking.request'].create({
                'loading_date': rec.loading_date if rec.loading_date else False,
                'customer_id': rec.partner_id.id,
                'payment_terms_id': rec.payment_term_id.id or '',
                'so_reference_id':rec.id,
                'lines_ids': [
                    (0, 0, {
                        'product_id': line.product_id.id,
                        'quantity': line.product_uom_qty,
                        'unit_price': line.price_unit,
                        'amount': line.price_subtotal,
                    })
                    for line in rec.order_line
                ],
            })
        return data

    def botton_action_booking_request(self):
        action=self.env['ir.actions.actions']._for_xml_id('logistic_old.action_booking_request')
        view_id=self.env.ref('logistic_old.booking_rquest_form').id
        action['res_id']=self.booking_request_ids[0].id
        action['views']=[[view_id,'form']]
        return action

