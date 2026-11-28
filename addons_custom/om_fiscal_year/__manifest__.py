# -*- coding: utf-8 -*-
# Part of VentaX. See LICENSE file for full copyright and licensing details.

{
    'name': 'VentaX 17 Fiscal Year & Lock Date',
    'version': '17.0.1.2',
    'category': 'Accounting',
    'summary': 'VentaX 17 Fiscal Year, Fiscal Year in VentaX 17, Lock Date in VentaX 17',
    'description': 'VentaX 17 Fiscal Year, Fiscal Year in VentaX 17',
    'live_test_url': 'https://www.youtube.com/watch?v=Kj4hR7_uNs4',
    'sequence': '1',
    'website': 'https://www.odoomates.tech',
    'author': 'VentaX Mates, VentaX SA',
    'maintainer': 'VentaX Mates',
    'license': 'LGPL-3',
    'support': 'odoomates@gmail.com',
    'depends': ['account'],
    'data': [
        'security/ir.model.access.csv',
        'security/account_security.xml',
        'wizard/change_lock_date.xml',
        'views/fiscal_year.xml',
        'views/settings.xml',
    ],
    'images': ['static/description/banner.png'],
}
