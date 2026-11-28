# -*- coding: utf-8 -*-
#############################################################################
#
#    VentaX partner with Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2023-TODAY VentaX partner with Cybrosys Technologies(<https://www.ventax.net.do>)
#    Author: VentaX partner with Cybrosys Techno Solutions(<https://www.ventax.net.do>)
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
    'name': "ChatGPT In VentaX",
    'version': '16.0.1.0.0',
    'category': 'Productivity',
    'summary': 'Manage ChatGPT in Systray',
    'description': """This module helps to access ChatGPT in Systray and Get 
     chat history""",
    'author': "VentaX partner with Cybrosys Techno Solutions",
    'company': 'VentaX partner with Cybrosys Techno Solutions',
    'maintainer': 'VentaX partner with Cybrosys Techno Solutions',
    'website': 'https://www.ventax.net.do',
    'depends': ['base', 'website'],
    'data': [
             'views/res_config_settings_views.xml'
    ],
    'assets': {
       'web.assets_backend': [
           '/odoo_chat_gpt/static/src/js/chat_gpt.js',
           '/odoo_chat_gpt/static/src/xml/chat_gpt_templates.xml',
           '/odoo_chat_gpt/static/src/css/chat_gpt.css'
       ],
   },
    'images': ['static/description/banner.jpg'],
    'license': 'LGPL-3',
    'installable': True,
    'auto_install': False,
    'application': False,
}
