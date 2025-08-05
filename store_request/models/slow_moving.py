from odoo import models, fields, api
from datetime import datetime, timedelta

class SlowMovingProductsReport(models.Model):
    _name = 'inventory.slow.moving.report'
    _description = 'Slow Moving Products Report'
    _rec_name = 'product_id'
    _auto = False  # This is a report model; no physical table in the database

    product_id = fields.Many2one('product.product', string='Product', readonly=True)
    last_movement_date = fields.Date(string='Last Movement Date', readonly=True)
    days_since_last_movement = fields.Integer(string='Days Since Last Movement', readonly=True)
    default_code = fields.Char(string='Reference', readonly=True)

    def init(self):
        # Create the SQL query for the report
        query = """
        CREATE OR REPLACE VIEW inventory_slow_moving_report AS (
            SELECT
                row_number() OVER () AS id,
                pp.id AS product_id,  
                pp.default_code AS default_code,  
                MAX(
                    COALESCE(
                        sm.date,  -- Date from stock movements
                        po.date_order  -- Date from purchase orders
                    )
                ) AS last_movement_date,
                DATE_PART('day', CURRENT_DATE - MAX(
                    COALESCE(
                        sm.date,
                        po.date_order
                    )
                )) AS days_since_last_movement
            FROM
                product_product pp
            JOIN product_template pt ON pp.product_tmpl_id = pt.id
            JOIN product_category pc ON pt.categ_id = pc.id
            LEFT JOIN stock_quant sq ON pp.id = sq.product_id
            LEFT JOIN stock_move sm ON sm.product_id = pp.id AND sm.state = 'done'
            LEFT JOIN stock_location sl ON sm.location_id = sl.id
            LEFT JOIN stock_warehouse sw ON sl.warehouse_id = sw.id
            LEFT JOIN purchase_order_line pol ON pol.product_id = pp.id
            LEFT JOIN purchase_order po ON pol.order_id = po.id AND po.state IN ('purchase', 'done')
            WHERE
                pt.type != 'service'  -- Exclude service-type products
                AND pt.active = True  -- Exclude archived products
            GROUP BY
                pp.id
        );
        """
        self.env.cr.execute(query)

    @api.model
    def notify_slow_moving_products(self):
        threshold = int(self.env['ir.config_parameter'].sudo().get_param('slow_moving_days', 30))
        slow_moving_products = self.search([('days_since_last_movement', '>=', threshold)])
        if slow_moving_products:
            # Logic to send notification or email
            message = "The following products are classified as slow-moving:\n" + \
                      "\n".join([product.product_id.display_name for product in slow_moving_products])
            self.env['mail.message'].create({
                'subject': 'Slow-Moving Products Alert',
                'body': message,
                'model': 'inventory.slow.moving.report',
            })



class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    slow_moving_days = fields.Integer(string="Slow-Moving Threshold (Days)", default=30)
    slow_moving_frequency = fields.Integer(string="Low Transaction Frequency (Movements)", default=5)

    def set_values(self):
        res = super(ResConfigSettings, self).set_values()
        self.env['ir.config_parameter'].sudo().set_param('slow_moving_days', self.slow_moving_days)
        self.env['ir.config_parameter'].sudo().set_param('slow_moving_frequency', self.slow_moving_frequency)
        return res

    @api.model
    def get_values(self):
        res = super(ResConfigSettings, self).get_values()
        res.update({
            'slow_moving_days': int(self.env['ir.config_parameter'].sudo().get_param('slow_moving_days', 30)),
            'slow_moving_frequency': int(self.env['ir.config_parameter'].sudo().get_param('slow_moving_frequency', 5)),
        })
        return res


#
# class VendorType(models.Model):
#     _name = 'vendor.type'
#     _description = 'Vendor Type'
#     _rec_name = "vendor_id"
#     _inherit = ["mail.thread", "mail.activity.mixin"]
#
#     vendor_id = fields.Many2one('res.partner', string='Vendor')
#     vendor_type = fields.Selection(
#         [
#             ('wholesale', 'Wholesale Supplier'),
#             ('import', 'Direct Importer')
#         ],
#         string="Vendor Type",
#         help="Classify the vendor as either a Wholesale Supplier or a Direct Importer"
#     )
#     description = fields.Text(string='Description')
#
#     _sql_constraints = [
#         (
#             'unique_vendor',
#             'UNIQUE(vendor_id)',
#             'A partner can only be assigned once!'
#         )
