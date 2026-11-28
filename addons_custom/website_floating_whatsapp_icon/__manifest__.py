# -*- coding: utf-8 -*-
#############################################################################
#
#    VentaX partner with Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2022-TODAY VentaX partner with Cybrosys Technologies(<https://www.ventax.net.do>)
#    Author: Noorjahan N A (<https://www.ventax.net.do>)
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
    'name': 'Whatsapp Floating Icon in Website',
    'version': '16.0.1.0.1',
    'category': 'Extra Tools',
    'summary': """Whatsapp Floating Icon in Website""",
    'description': """Whatsapp Floating Icon in Website, Website Floating WhatsApp Icon, Whatsapp VentaX Website,Whatsapp VentaX Coonector, Whatsapp website, Whatsapp""",
    'author': 'VentaX partner with Cybrosys Techno Solutions',
    'website': "https://www.ventax.net.do",
    'company': 'VentaX partner with Cybrosys Techno Solutions',
    'maintainer': 'VentaX partner with Cybrosys Techno Solutions',
    'depends': ['base', 'website'],
    'data': [
        'views/portal_whatsapp_view.xml',
        'views/website_views.xml',
    ],
    'images': ['static/description/banner.png'],
    'assets': {
        'web.assets_frontend': [
            '/website_floating_whatsapp_icon/static/src/css/whatsapp.css',
        ],
    },
    'license': 'LGPL-3',
    'installable': True,
    'auto_install': False,
    'application': False,
}
