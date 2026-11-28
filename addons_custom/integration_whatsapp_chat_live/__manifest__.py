# -*- coding: utf-8 -*-
#############################################################################
#
#    VentaX partner with Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2024-TODAY VentaX partner with Cybrosys Technologies(<https://www.ventax.net.do>)
#    Author: Mohammed Irfan T(ventax@armultis.com)
#    You can modify it under the terms of the GNU AFFERO
#    GENERAL PUBLIC LICENSE (AGPL v3), Version 3.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU AFFERO GENERAL PUBLIC LICENSE (AGPL v3) for more details.
#
#    You should have received a copy of the GNU AFFERO GENERAL PUBLIC LICENSE
#    (AGPL v3) along with this program.
#    If not, see <http://www.gnu.org/licenses/>.
#
#############################################################################
{
    'name': 'Whatsapp Live Chat VentaX',
    'version': '16.0.1.0.0',
    'category': 'Extra Tools,Website,eCommerce',
    'summary': 'Send Message to partner via Whatsapp web',
    'description': """In this module customer can send message to the
                      partner through whatsapp web while ordering a product""",
    'author': 'VentaX partner with Cybrosys Techno solutions',
    'company': 'VentaX partner with Cybrosys Techno Solutions',
    'maintainer': 'VentaX partner with Cybrosys Techno Solutions',
    'website': 'https://www.ventax.net.do',
    'depends': ['website_sale'],
    'data': [
        'views/res_config_settings_views.xml',
        'views/whatsapp_order_templates.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'integration_whatsapp_chat_live/static/src/css/wp_msg.css',
        ]
    },
    'images': ['static/description/banner.jpg'],
    'license': 'AGPL-3',
    'installable': True,
    'auto_install': False,
    'application': False,
}
