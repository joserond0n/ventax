# -*- coding: utf-8 -*-
###############################################################################
#
#    VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2024-TODAY VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Technologies(<https://www.ventax.net.do>)
#    Author: Aysha Shalin (<contact@armultis.com, odoo@ventax.net.do>)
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
###############################################################################
{
    'name': 'VentaX CyberSource Payment Gateway',
    'version': '17.0.1.0.0',
    'category': 'eCommerce ',
    'summary': """Make payments using Cybersource payment provider from website
    shop.""",
    'description': """This module enables customers to pay for their order from
    the website through the Cybersource payment gateway, which is a payment
    provider. It provides easy and fast payment processing through
    Cybersource.""",
    'author': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
    'company': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
    'maintainer': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
    'website': 'https://www.ventax.net.do',
    'depends': ['payment', 'website_sale'],
    'data': [
        'views/payment_templates.xml',
        'data/cybersource_payment_method_data.xml',
        'data/cybersource_payment_provider_data.xml',
        'views/payment_provider_views.xml',
        'views/payment_transaction_views.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            '/advanced_payment_cybersource/static/src/js/payment_form.js',
        ],
    },
    'external_dependencies': {
        'python': ['cybersource-rest-client-python']
    },
    'post_init_hook': 'post_init_hook',
    'uninstall_hook': 'uninstall_hook',
    'images': ['static/description/banner.jpg'],
    'license': 'LGPL-3',
    'installable': True,
    'auto_install': False,
    'application': False,
}
