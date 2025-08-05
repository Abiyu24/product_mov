from odoo import models, fields, api
from odoo.exceptions import ValidationError

class CustomerOrderLineWizard(models.TransientModel):
    _name = 'customer.order.line.wizard'
    _description = 'Add Multiple Order Lines'

    order_id = fields.Many2one('customer.order', string='Order', required=True)
    line_ids = fields.One2many('customer.order.line.wizard.line', 'wizard_id', string='Lines')

    @api.model
    def default_get(self, fields):
        res = super().default_get(fields)
        if 'order_id' in fields and not res.get('order_id'):
            res['order_id'] = self._context.get('active_id')
        return res

    def action_confirm(self):
        self.ensure_one()
        for line in self.line_ids:
            if line.quantity <= 0:
                raise ValidationError("Quantity must be greater than zero for product: %s" % line.product_id.name)
            if line.quantity > 0:
                self.order_id.order_line_ids.create({
                    'order_id': self.order_id.id,
                    'product_id': line.product_id.id,
                    'quantity': line.quantity,
                    'unit_price': line.unit_price,
                    'subtotal': line.subtotal,
                })
        return {'type': 'ir.actions.act_window_close'}

class CustomerOrderLineWizardLine(models.TransientModel):
    _name = 'customer.order.line.wizard.line'
    _description = 'Wizard Line'

    wizard_id = fields.Many2one('customer.order.line.wizard', string='Wizard')
    product_id = fields.Many2one('product.product', string='Product', required=True)
    quantity = fields.Float(string='Quantity', default=1.0)
    unit_price = fields.Float(string='Unit Price', compute='_compute_prices', store=True)
    subtotal = fields.Float(string='Subtotal', compute='_compute_prices', store=True)

    @api.depends('product_id', 'quantity')
    def _compute_prices(self):
        for line in self:
            if line.product_id:
                line.unit_price = line.product_id.list_price
                line.subtotal = line.quantity * line.unit_price
            else:
                line.unit_price = 0.0
                line.subtotal = 0.0