# -*- coding: utf-8 -*-
# Part of VentaX. See LICENSE file for full copyright and licensing details.
{
    'name': 'Saudi Arabia - Point of Sale',
    'author': 'VentaX S.A.',
    'category': 'Accounting/Localizations/Point of Sale',
    'icon': '/l10n_sa/static/description/icon.png',
    'description': """
Saudi Arabia POS Localization
    """,
    'license': 'LGPL-3',
    'depends': [
        'l10n_gcc_pos',
        'l10n_sa',
    ],
    'assets': {
        'point_of_sale.assets': [
            'web/static/lib/zxing-library/zxing-library.js',
            'l10n_sa_pos/static/src/js/models.js',
            'l10n_sa_pos/static/src/xml/OrderReceipt.xml',
            'l10n_sa_pos/static/src/css/pos_receipt.css',
        ]
    },
    'auto_install': True,
}
