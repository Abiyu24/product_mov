{
    'name': 'Store Requestion',
    'version': '1.0',
    'summary': 'Manage Store Requestion.',
    'depends': ['base', 'stock', 'hr', 'custom_purchase_order', 'hr_employee_self_service'],
    # Ensure this module is installed
    'data': [

        'security/store_request_security.xml',

        'security/ir.model.access.csv',

        'data/store_request_seq.xml',
        'data/customer_order_seq.xml',
        'report/delivery_order_report.xml',
        'report/report_goods_receiving.xml',
        #'report/afro_stock_request.xml',
        'report/report_grn.xml',
        'report/report_don.xml',
        'report/report_request_action.xml',

        'views/order_type_views.xml',
        'views/store_request_view.xml',
        'views/customer_order_views.xml',
        'views/stock_piking_views.xml',
        #'views/delivery_order_transfer_views.xml',
        #'views/good_reciving_note_transfer_views.xml',
        'views/stock_piking_reciving_views.xml',
        'views/store_issue_views.xml',
        'views/transfer_note_views.xml',
        #'views/product_movement_report_views.xml',
        'wizard/customer_order_line_wizard.xml',

    ],
    'assets': {

    },
    'installable': True,
    'application': False,
    "license": "LGPL-3",
}
