# -*- coding: utf-8 -*-
################################################################################
#
#    VentaX partner with Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2022-TODAY VentaX partner with Cybrosys Technologies(<https://www.ventax.net.do>).
#    Author: Ammu(ventax@armultis.com)
#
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
################################################################################


{
    'name': 'VentaX ChatGPT Connector',
    'version': '16.0.1.0.2',
    'summary': 'VentaX ChatGPT  Connector',
    'description': 'Allows the application to leverage the capabilities of the GPT language model to generate human-like responses,VentaX ChatGPT  Connector,VentaX ChatGPT,ChatGPT, chatgpt odoo connector, chatgpt',
    'author': 'VentaX partner with Cybrosys Techno Solutions',
    'company': 'VentaX partner with Cybrosys Techno Solutions',
    'maintainer': 'VentaX partner with Cybrosys Techno Solutions',
    'website': 'https://www.ventax.net.do',
    'license': 'AGPL-3',
    'depends': ['base', 'website'],
    'data': [
        'views/chatgpt_menu.xml',
        'views/chatgpt_setting_views.xml',
        'views/chatgpt_template.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'odoo_chatgpt_connector/static/src/js/submit_request.js',
            'odoo_chatgpt_connector/static/src/css/container.css'
        ],
    },
    'images': ['static/description/banner.png'],
    'installable': True,
    'application': False,
    'auto_install': False,
}
