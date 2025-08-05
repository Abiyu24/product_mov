from odoo import models, fields, api
from dateutil.relativedelta import relativedelta


class ProductMovementReport(models.Model):
    _name = 'product.movement.report'
    _description = 'Product Movement Status Report'
    _order = 'movement_status, product_id'

    product_id = fields.Many2one('product.product', string='Product', required=True, readonly=True)
    default_code = fields.Char(string='Part Number', related='product_id.default_code', readonly=True)
    unit_price = fields.Float(string='Unit Price', related='product_id.list_price', readonly=True)
    movement_status = fields.Selection([
        ('fast', 'Fast-Moving'),
        ('moderate', 'Moderate-Moving'),
        ('slow', 'Slow-Moving'),
        ('new', 'New Item - Not Yet Measured')
    ], string='Movement Status', compute='_compute_movement_status', store=True)
    status_description = fields.Text(string='Status Criteria', compute='_compute_status_description')
    #product_name = fields.Char(string='Product Name', related='product_id.name', readonly=True)

    #@api.depends('product_id')
    #def _compute_movement_status(self):
     #   for record in self:
      #      if not record.product_id:
       #         record.movement_status = False
        #        continue

         #   product = record.product_id
          #  six_months_ago = fields.Date.today() - relativedelta(months=6)
          #  one_month_ago = fields.Date.today() - relativedelta(months=1)

          #  moves = self.env['stock.move'].search([
           #     ('product_id', '=', product.id),
            #    ('date', '>=', six_months_ago),
             #   ('state', '=', 'done')
           # ])

            #refills = moves.filtered(lambda m: m.picking_code == 'incoming')
            #recent_refills = refills.filtered(lambda r: r.date >= one_month_ago)

            #if product.create_date >= one_month_ago and not refills:
             #   record.movement_status = 'new'
           # elif len(recent_refills) >= 1 or len(refills) >= 3:
            #    record.movement_status = 'fast'
            #elif len(recent_refills) == 1 or len(refills) == 2:
             #   record.movement_status = 'moderate'
            #else:
             #   record.movement_status = 'slow'

    @api.depends('product_id')
    def _compute_movement_status(self):
        for record in self:
            if not record.product_id:
                record.movement_status = False
                continue

            product = record.product_id
            six_months_ago = fields.Date.today() - relativedelta(months=6)
            one_month_ago = fields.Date.today() - relativedelta(months=1)

            moves = self.env['stock.move'].search([
                ('product_id', '=', product.id),
                ('date', '>=', six_months_ago),
                ('state', '=', 'done')
            ])

            refills = moves.filtered(lambda m: m.picking_code == 'incoming')
            recent_refills = refills.filtered(lambda r: r.date.date() >= one_month_ago)

            if product.create_date and product.create_date.date() >= one_month_ago and not refills:
                record.movement_status = 'new'
            elif len(recent_refills) >= 1 or len(refills) >= 3:
                record.movement_status = 'fast'
            elif len(recent_refills) == 1 or len(refills) == 2:
                record.movement_status = 'moderate'
            else:
                record.movement_status = 'slow'
    
    def _compute_status_description(self):
        for record in self:
            if record.movement_status == 'fast':
                record.status_description = "1 or more refills in last month OR 3+ refills in last 6 months"
            elif record.movement_status == 'moderate':
                record.status_description = "1 refill in last month OR exactly 2 refills in last 6 months"
            elif record.movement_status == 'slow':
                record.status_description = "0 refills in last month AND less than 2 refills in last 6 months"
            elif record.movement_status == 'new':
                record.status_description = "Recently refilled (within last 30 days) with no refill activity yet"
            else:
                record.status_description = ""

    def init(self):
        """Initialize the report by populating with all products"""
        # First check if table exists to avoid errors on first install
        self.env.cr.execute("SELECT to_regclass('product_movement_report')")
        if not self.env.cr.fetchone()[0]:
            return

        # Clear existing records
        self.env.cr.execute("DELETE FROM product_movement_report")

        # Insert all products
        products = self.env['product.product'].search([])
        for product in products:
            self.create({'product_id': product.id})

   
    def print_pdf_report(self):
        return self.env.ref('product_movement_report.action_report_product_movement').report_action(self)