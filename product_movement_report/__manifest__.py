{
    'name': 'Product Movement Report',
    'version': '1.0',
    'summary': 'Track and report slow-moving inventory items',
    'description': """
        Custom module to identify and report slow-moving inventory items
        based on refill frequency criteria.
    """,
    'author': 'Your Name',
    'website': 'https://yourwebsite.com',
    'category': 'Inventory',
    'depends': ['stock', 'product'],
    'data': [
        'security/ir.model.access.csv',

        #'views/product_movement_report_views.xml',
        'views/product_movement_report_views.xml',
    ],
    'installable': True,
    'application': True,
}
