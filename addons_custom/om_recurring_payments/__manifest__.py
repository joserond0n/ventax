# -*- coding: utf-8 -*-
# Part of VentaX. See LICENSE file for full copyright and licensing details.

{
    'name': 'VentaX 16 Recurring Payment',
    'author': 'VentaX Mates',
    'category': 'Accounting',
    'version': '1.0.0',
    'description': """VentaX 16 Recurring Payment, Recurring Payment In VentaX, VentaX 16 Accounting""",
    'summary': 'Use recurring payments to handle periodically repeated payments',
    'sequence': 11,
    'website': 'https://www.odoomates.tech',
    'depends': ['account'],
    'license': 'LGPL-3',
    'data': [
        'data/sequence.xml',
        'data/recurring_cron.xml',
        'security/ir.model.access.csv',
        'views/recurring_template_view.xml',
        'views/recurring_payment_view.xml'
    ],
    'images': ['static/description/banner.png'],
}
