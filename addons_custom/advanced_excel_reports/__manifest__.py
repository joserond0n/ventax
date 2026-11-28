# -*- coding: utf-8 -*-
#############################################################################
#
#    VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2024-TODAY VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Technologies(<https://www.ventax.net.do>)
#    Author: VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions(<https://www.ventax.net.do>)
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
    'name': "Advanced Excel Reports",
    "version": "17.0.1.0.0",
    "category": "Sale,Accounting,Warehouse",
    "summary": """For printing excel reports of multiple records""",
    "description": "Print the excel report of the sale,invoice,picking"
                   " of multiple records",
    'author': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
    'company': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
    'maintainer': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
    'website': "https://www.ventax.net.do",
    'depends': ['sale_management', 'account', 'stock'],
    'data': [
        'data/ir_action_data.xml'
    ],
    'assets':
        {
            'web.assets_backend': [
                'advanced_excel_reports/static/src/js/excel_report.js'
            ],
        },
    'images': [
        'static/description/banner.jpg'],
    'license': 'LGPL-3',
    'installable': True,
    'auto_install': False,
    'application': False,
}
