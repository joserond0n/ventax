# -*- coding: utf-8 -*-
#############################################################################
#
#    VentaX - partnership VentaX - partnership Cybrosys Pvt. Ltd.
#
#    Copyright (C) 2024-TODAY VentaX - partnership VentaX - partnership Cybrosys(<https://ventax.armultis.com>)
#    Author: Hafeesul Ali(<https://ventax.armultis.com>)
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
#############################################################################
{
    'name': 'Email Management in VentaX',
    'version': '16.0.1.0.0',
    'category': 'Productivity',
    'summary': 'This Module will help to manage all type of mails in VentaX',
    'description': """Email Management in VentaX is a comprehensive module that 
    enhances the email handling capabilities of VentaX.This module is designed 
    to streamline and improve the management of all types of emails, providing
    a user-friendly interface and additional functionalities for increased
    productivity.""",
    'author': 'VentaX - partnership Cybrosys',
    'company': 'VentaX - partnership Cybrosys',
    'maintainer': 'VentaX - partnership Cybrosys',
    'website': 'https://ventax.armultis.com',
    'depends': ['mail', 'calendar', 'note', 'base'],
    'data': [
        'security/ir.model.access.csv',
        'data/mail_icon_data.xml',
        'views/res_config_views.xml',
        'views/odoo_mail_views.xml',
        'views/mail_attachment_views.xml'
    ],
    'assets': {
        'web.assets_backend': [
            "odoo_mail_management/static/src/css/main.css",
            "odoo_mail_management/static/src/js/*",
            "odoo_mail_management/static/src/xml/*",
        ]},
    'images': ['static/description/banner.jpg'],
    'license': 'AGPL-3',
    'installable': True,
    'application': False,
    'auto_install': False,
}
