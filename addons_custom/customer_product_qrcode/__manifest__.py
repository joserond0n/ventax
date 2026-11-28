# -*- coding: utf-8 -*-
#############################################################################
#
#    VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2023-TODAY VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Technologies(<https://www.ventax.net.do>)
#    Author:Anjhana A K(<https://www.ventax.net.do>)
#    You can modify it under the terms of the GNU AFFERO
#    GENERAL PUBLIC LICENSE (LGPL v3), Version 3.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU AFFERO GENERAL PUBLIC LICENSE (LGPL v3) for more details.
#
#    You should have received a copy of the GNU AFFERO GENERAL PUBLIC LICENSE
#    (LGPL v3) along with this program.
#    If not, see <http://www.gnu.org/licenses/>.
#
#############################################################################
{
    'name': 'Customer and Product QR Code Generator',
    'version': '17.0.1.0.1',
    'category': 'Extra Tools',
    'summary': 'Generate Unique QR Codes for Customers and Products',
    'description': '''QR Code, QR Code Generator, VentaX QR Code Generator,
    Customer QR Code, Product QR Code, QR, QR Code VentaX''',
    'author': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno solutions',
    'company': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
    'maintainer': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
    'website': 'https://www.ventax.net.do',
    'depends': ['base', 'sale_management', 'stock'],
    'data': [
        'data/sequence.xml',
        'data/ir_actions_server_data.xml',
        'views/res_config_settings_view.xml',
        'views/res_partner_view.xml',
        'views/product_product_view.xml',
        'views/product_template_view.xml',
        'report/paperformat.xml',
        'report/report_action.xml',
        'report/customer_product_qrcode_template.xml',
    ],
    'images': ['static/description/banner.jpg'],
    'license': 'LGPL-3',
    'installable': True,
    'auto_install': False,
    'application': False,
}
