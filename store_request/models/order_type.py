from odoo import models, fields, api,_
from odoo.exceptions import ValidationError


class OrderType(models.Model):
    _name = 'order.type'
    _description = 'Customer Order  Type'

    #order_type = fields.Char(string="Order Type", requird='True')

    #customer_order_id = fields.Many2one('customer.order', string='Order type')
    name = fields.Char(string="Order Type", required=True, translate=True)
    code = fields.Char(string="Code", help="Short code for the order type")

    #customer_order_id = fields.Many2one(
    #'customer.order',
    #string='Customer Order',
    #help="Related customer order"
    #)

    _sql_constraints = [
    ('name_uniq', 'unique(name)', 'Order type must be unique!'),
   ]


    @api.constrains('name')
    def _check_name(self):
      for record in self:
        if not record.name:
            raise ValidationError(_("Order type name cannot be empty!"))