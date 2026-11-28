# -*- coding: utf-8 -*-
#############################################################################
#
#    VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2024-TODAY VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Technologies(<https://www.ventax.net.do>)
#    Author: Gayathri v (contact@armultis.com, odoo@ventax.net.do)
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
    'name': "Machine Repair Barcode Scanner",
    'version': '17.0.1.0.0',
    'category': 'Manufacturing',
    'summary': 'Barcode Scanner in Repair Orders',
    'description': """This module helps to generates EAN13 standard barcode for 
     Product and create a repair order by scanning the barcode.""",
    'author': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
    'company': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
    'maintainer': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
    'website': "https://www.ventax.net.do",
    'depends': ['base_machine_repair_management'],
    'data': [
        'views/machine_repair_views.xml',
        'views/product_product_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'machine_repair_barcode_scanner/static/src/js/machine_barcode_scan.js',
            'machine_repair_barcode_scanner/static/src/js/quagga.js',
            'machine_repair_barcode_scanner/static/src/css/styles.css',
            'machine_repair_barcode_scanner/static/src/xml/'
            'machine_repair_barcode_templates.xml',
        ],
    },
    'images': [
        'static/description/banner.jpg',
    ],
    'license': 'LGPL-3',
    'installable': True,
    'auto_install': False,
    'application': False,
}
