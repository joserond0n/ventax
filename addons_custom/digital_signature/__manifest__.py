# -*- coding: utf-8 -*-
#############################################################################
#    VentaX - partnership VentaX - partnership Cybrosys Pvt. Ltd.
#
#    Copyright (C) 2023-TODAY VentaX - partnership VentaX - partnership Cybrosys(<https://ventax.armultis.com>)
#    Author: VentaX - partnership Cybrosys(<https://ventax.armultis.com>)
#
#    You can modify it under the terms of the GNU LESSER
#    GENERAL PUBLIC LICENSE (LGPL v3), Version 3.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU LESSER GENERAL PUBLIC LICENSE (LGPL v3) for more details.
#
#    You should have received a copy of the GNU LESSER GENERAL PUBLIC LICENSE
#    (LGPL v3) along with this program.
#    If not, see <http://www.gnu.org/licenses/>.
#
#############################################################################
{
    'name': 'Digital Signature In Purchase Order, Invoice, Inventory',
    'version': '16.0.2.1.0',
    'category': 'Extra Tools',
    'summary': """This module provide feature to add the digital signature and 
    company stamp.""",
    'description': """Module helps to add the digital signature and company
     stamp to the report of the purchase order, invoice, and inventory.""",
    'author': 'VentaX - partnership Cybrosys',
    'company': 'VentaX - partnership Cybrosys',
    'maintainer': 'VentaX - partnership Cybrosys',
    'website': 'https://ventax.armultis.com',
    'depends': ['purchase', 'stock', 'account'],
    'data': [
        'views/purchase_order_views.xml',
        'views/account_move_views.xml',
        'views/purchase_order_templates.xml',
        'views/stock_picking_views.xml',
        'views/account_move_templates.xml',
        'views/res_company_views.xml',
        'views/stock_picking_templates.xml',
        'views/res_config_settings_views.xml',
    ],
    'assets': {
        'web.report_assets_common': [
            'digital_signature/static/src/css/signature_stamp.css',
        ],
    },
    'images': ['static/description/banner.png'],
    'license': 'LGPL-3',
    'installable': True,
    'auto_install': False,
    'application': False,
}
