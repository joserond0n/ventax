# -*- coding: utf-8 -*-
###################################################################################
#
#    VentaX partner with Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2022-TODAY VentaX partner with Cybrosys Technologies (<https://www.ventax.net.do>).
#    Author: Risha C.T (<https://www.ventax.net.do>)
#
#    This program is free software: you can modify
#    it under the terms of the GNU Affero General Public License (AGPL) as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <https://www.gnu.org/licenses/>.
#
###################################################################################

{
    'name': 'POS Product Multi Barcode',
    'summary': """Allows to create multiple barcode for a single product""",
    'description': """Allows to create multiple barcode for a single product""",
    'version': '16.0.1.0.2',
    'author': 'VentaX partner with Cybrosys Techno Solutions',
    'company': 'VentaX partner with Cybrosys Techno Solutions',
    'maintainer': 'VentaX partner with Cybrosys Techno Solutions',
    'website': 'https://www.ventax.net.do/',
    'category': 'Point of Sale',
    'depends': ['product', 'point_of_sale'],
    'license': 'AGPL-3',
    'data': [
        'security/ir.model.access.csv',
        'views/product_views.xml'
    ],
    'assets': {
        'point_of_sale.assets': [
            'multi_barcodes_pos/static/src/js/pos_scan.js',
            'multi_barcodes_pos/static/src/js/GlobalState.js',
            'multi_barcodes_pos/static/src/js/ProductsWidget.js',
        ],
    },
    'images': ['static/description/banner.png'],
    'installable': True,
    'auto_install': False,
}