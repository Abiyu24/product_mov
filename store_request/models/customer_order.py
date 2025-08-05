from odoo import models, fields, api,_
from odoo.exceptions import ValidationError


class CustomerOrder(models.Model):
    _name = 'customer.order'
    _description = 'Customer Order'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Order Number', readonly=True, default='Costumer Order')
    partner_id = fields.Many2one('res.partner', string='Customer', required=True)
    department_id = fields.Many2one('hr.department', string='Department', required=True)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('approved', 'Approved'),
    ], string='Status', default='draft', tracking=True)
    quantity = fields.Float(string='Quantity', default=1.0)
    #foreign_purchase_request_id = fields.One2many('foreign.purchase.request', string='Foreign Purchase Request')
    #without_rfq_local_purchase_id = fields.One2many('without.rfq.local.purchase','customer_order_ids', string='Direct Purchase Requests')
    #local_purchase_request_id = fields.One2many('local.purchase.request','customer_order_ids', string='Local Purchase Requests')
    order_line_ids = fields.One2many('customer.order.line', 'order_id', string='Order Lines')
    #total_amount = fields.Float(string='Total', compute='_compute_total_amount', store=True)
    request_date = fields.Date(string='Request Date')
    store_request_id=fields.One2many('store.request.request','customer_order_ids',string='Store Request')
    #order_type_id = fields.One2many('order.type' ,'customer_order_id' ,string='Order Type')
    #reference = fields.Char(string='REFERENCE', required=True, copy=False, readonly=True, default=lambda self: _("New"))
    reference = fields.Char(string="Reference", readonly=True, required=True, copy=False,
                            default=lambda self: self.env['ir.sequence'].next_by_code('customer.order'))
    #order_types = fields.Char('order_type_id.order.type', string='Order Type')
    order_type_id = fields.Many2one(
        'order.type',
        string='Order Type',
        required=True,
        help="Select the type of order"
    )
    @api.depends('order_line_ids.subtotal')
    def _compute_total_amount(self):
        for order in self:
            order.total_amount = sum(line.subtotal for line in order.order_line_ids)

    @api.constrains('order_line_ids')
    def _check_order_lines(self):
        for order in self:
            if not order.order_line_ids and order.state in ('submitted', 'approved'):
                raise ValidationError('At least one order line is required before submitting or approving.')


   # @api.model_create_multi
    #def create(self, vals):
       # if vals.get('name', '/') == '/':
         #   vals['name'] = self.env['ir.sequence'].next_by_code('customer.order') or '/'
        #return super(CustomerOrder, self).create(vals)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'co') == '/':
                vals['name'] = self.env['ir.sequence'].next_by_code('customer.order') or 'co'
        return super().create(vals_list)

    def action_submit(self):
        self.state = 'submitted'

    def action_approved(self):
        self.state = 'approved'

    def action_add_line(self):
        self.ensure_one()
        default_product = self.env['product.product'].search([], limit=1)
        if not default_product:
            raise ValidationError('No products available. Please create a product first.')
        self.order_line_ids.create({
            'order_id': self.id,
            'product_id': default_product.id,
            'quantity': 1.0,
        })


class CustomerOrderLine(models.Model):
    _name = 'customer.order.line'
    _description = 'Customer Order Line'

    order_id = fields.Many2one('customer.order', string='Order', required=True, ondelete='cascade')
    product_id = fields.Many2one('product.product', string='Product', required=True)
    quantity = fields.Float(string='Quantity', default=1.0)
    unit_price = fields.Float(string='Unit Price', related='product_id.list_price', readonly=True)
    subtotal = fields.Float(string='Subtotal', compute='_compute_subtotal', store=True)
    description = fields.Text(string='Description')
    pin_number = fields.Char(string='PIN Number', size=10)
    

    @api.depends('quantity', 'unit_price')
    def _compute_subtotal(self):
        for line in self:
            line.subtotal = line.quantity * line.unit_price

    @api.constrains('quantity')
    def _check_quantity(self):
        for line in self:
            if line.quantity <= 0:
                raise ValidationError('Quantity must be positive.')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if 'unit_price' not in vals and vals.get('product_id'):
                product = self.env['product.product'].browse(vals['product_id'])
                vals['unit_price'] = product.list_price
            if 'subtotal' not in vals and 'quantity' in vals and 'unit_price' in vals:
                vals['subtotal'] = vals['quantity'] * vals['unit_price']
        return super().create(vals_list)