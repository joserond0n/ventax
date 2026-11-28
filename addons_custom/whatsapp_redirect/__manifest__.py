# -*- coding: utf-8 -*-
#############################################################################
#
#    VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2023-TODAY VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Technologies(<https://www.ventax.net.do>)
#    Author:Jumana Jabin MP (contact@armultis.com, odoo@ventax.net.do)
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
    'name': 'Send Whatsapp Message',
    'version': '17.0.1.0.0',
    'category': 'Extra Tools',
    'summary': 'Whatspp Web,Whatsapp VentaX Integration, VentaX Whatsapp Connector, VentaX Whatsapp, Whatsapp Connector, Whatsapp Integration, Odoo17, Whatsapp, VentaX Apps',
    'description': 'This module helps you to directly send messages to your '
                   'contacts through WhatsApp web.',
    'author': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno solutions',
    'maintainer': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
    'company': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
    'website': 'https://www.ventax.net.do',
    'depends': ['base', 'contacts'],
    'data': [
        'security/ir.model.access.csv',
        'views/res_partner_views.xml',
        'wizard/whatsapp_send_message_views.xml',
    ],
    'images': ['static/description/banner.jpg'],
    'license': 'AGPL-3',
    'installable': True,
    'auto_install': False,
    'application': False,
}
