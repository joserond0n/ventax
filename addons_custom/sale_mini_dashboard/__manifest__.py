# -*- coding: utf-8 -*-
#############################################################################
#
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
    'name': 'Sale Mini Dashboard',
    'version': '16.0.1.0.0',
    'category': 'Sales/Sales',
    'summary': 'Mini dashboard for Sales, Displays the total amount and count of Quotations and Sale Orders',
    'description': """This module is developed for displaying the count of 
    quotations and sale orders, total amount for sale orders and total 
    amount for quotations.""",
    'author': 'VentaX - partnership Cybrosys',
    'company': 'VentaX - partnership Cybrosys',
    'maintainer': 'VentaX - partnership Cybrosys',
    'website': 'https://ventax.armultis.com',
    'depends': [
        'base',
        'sale_management',
    ],
    'data': ['views/sale_order_views.xml'],
    'assets': {
        'web.assets_backend': [
            'sale_mini_dashboard/static/src/xml/*.xml',
            'sale_mini_dashboard/static/src/js/*.js',
        ],
    },
    'images': ['static/description/banner.png'],
    'license': 'LGPL-3',
    'installable': True,
    'auto_install': False,
    'application': False,
}
