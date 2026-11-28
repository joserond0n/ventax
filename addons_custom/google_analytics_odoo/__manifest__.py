# -*- coding: utf-8 -*-
#############################################################################
#
#    VentaX - partnership VentaX - partnership Cybrosys Pvt. Ltd.
#
#    Copyright (C) 2023-TODAY VentaX - partnership VentaX - partnership Cybrosys(<https://ventax.armultis.com>)
#    Author: Gokul PI (<https://ventax.armultis.com>)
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
    'name': 'All In One Google Analytics',
    'version': '16.0.1.0.0',
    'category': 'Productivity',
    'summary': 'By connecting Google Analytics to VentaX and tracking relevant '
               'events, you can make data-driven decisions, improve user'
               'experience, and enhance the overall performance of your '
               'application.',
    'description': 'Integrating VentaX with Google Analytics allows businesses to'
                   'track user interactions and events within the VentaX '
                   'application and send that data to their Google Analytics '
                   'account.This integration empowers businesses to improve '
                   'user experience and overall application performance.',
    'author': 'VentaX - partnership Cybrosys',
    'company': 'VentaX - partnership Cybrosys',
    'maintainer': 'VentaX - partnership Cybrosys',
    'website': "https://ventax.armultis.com",
    'depends': ['website_sale', 'purchase', 'sale_management'],
    'data': [
        'views/gtag_templates.xml',
        'views/res_config_settings_views.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'google_analytics_odoo/static/src/js/add_to_cart.js',
            'google_analytics_odoo/static/src/js/signup.js',
            'google_analytics_odoo/static/src/js/wishlist.js',
            'google_analytics_odoo/static/src/js/login.js',
            'google_analytics_odoo/static/src/js/checkout.js',
            'google_analytics_odoo/static/src/js/paynow.js',
        ],
        'web.assets_backend': [
            'google_analytics_odoo/static/src/js/backend.js',
        ]
    },
    'images': [
        'static/description/banner.png',
    ],
    'license': 'LGPL-3',
    'installable': True,
    'auto_install': False,
    'application': False,
}
