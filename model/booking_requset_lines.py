import required

from odoo import models,fields,api

class BookingRequestLine(models.Model):
   _name = "booking.request.line"
   _description = 'Booking Request line'

   product_id=fields.Many2one('product.template' ,required=1)
   image=fields.Binary()
   quantity=fields.Float()
   unit_price=fields.Float()
   amount=fields.Float(compute='_compute_amount')
   booking_request_id=fields.Many2one('booking.request')
   net_weight=fields.Float()
   gross_weight=fields.Float()
   container_number=fields.Many2one('container.line')
   b_l_number=fields.Char(related='container_number.b_l_number', string='B/L Number')


   @api.depends('quantity','unit_price')
   def _compute_amount(self):
      for rec in self:
         rec.amount= rec.unit_price * rec.quantity




class ContainerLine(models.Model):
   _name = 'container.line'
   _description = 'Container Line'
   _rec_name = 'container_name'

   shipping_line_name=fields.Many2one('logistic.shipping.line')
   container_name=fields.Char()
   b_l_number=fields.Char(string='B/L Number')
   loading_date=fields.Datetime()
   cutoff_date=fields.Date()
   booking_request2_id=fields.Many2one('booking.request')