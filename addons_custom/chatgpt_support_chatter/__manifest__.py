# -*- coding: utf-8 -*-
################################################################################
#
#    VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Technologies Pvt. Ltd.
#    Copyright (C) 2024-TODAY VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Technologies(<https://www.ventax.net.do>).
#    Author: Mruthul Raj (contact@armultis.com, odoo@ventax.net.do)
#
#    This program is free software: you can modify
#    it under the terms of the GNU LESSER GENERAL PUBLIC LICENSE (LGPL v3) as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU LESSER GENERAL PUBLIC LICENSE for more details.
#
#    You should have received a copy of the GNU LESSER GENERAL PUBLIC LICENSE
#    along with this program.  If not, see <https://www.gnu.org/licenses/>.
#
################################################################################
{
    'name': "ChatGPT Support Chatter",
    'version': '17.0.1.0.0',
    'category': 'Extra Tools',
    'description': 'ChatGPT in Chatter',
    'summary': 'Add Messages in Chatter using ChatGPT AI',
    'author': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
    'company': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
    'maintainer': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
    'images': ['static/description/banner.jpg'],
    'website': 'https://www.ventax.net.do',
    'depends': ['base', 'mail','web_editor'],
    'data': [
    ],
    'assets': {
        'web.assets_backend': [
            ('include', 'web_editor.assets_wysiwyg'),
            'chatgpt_support_chatter/static/src/discuss/ChatGPT/common/composer.xml',
            'chatgpt_support_chatter/static/src/discuss/ChatGPT/common/composer_patch.js'
        ],
    },
    'license': 'LGPL-3',
    'installable': True,
    'application': False,
    'auto_install': False,
}
