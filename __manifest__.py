{
    'name': 'logictic',
    'author': 'Nader ghai',
    'category': 'Sales',
    'version': '19.0.0.1.0',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'sale_management',
        'account',
        'stock',
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/sequane.xml',
        'views/base_menu.xml',
        'views/booking_rquest.xml',
        'views/sales_order.xml',
        'views/logistic_part.xml',
        'views/shipping_name.xml',
        'views/loading_request.xml',

    ],
    'application': True,
    'installable': True,
}
