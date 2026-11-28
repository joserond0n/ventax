# -*- coding: utf-8 -*-
################################################################################
#
#    VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2024-TODAY VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Technologies(<https://www.ventax.net.do>).
#    Author: Abbas(contact@armultis.com, odoo@ventax.net.do)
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
    'name': "Table Reservation in POS",
    'version': '17.0.1.0.0',
    'category': 'Point of Sale',
    'summary': """The Table Reservation in Pos module is used to facilitate
    the management of reservations""",
    'description': 'The Table Reservation in Pos module is a comprehensive'
                   ' solution that combines reservation management with the '
                   'functionality of a reserve table in POS system.',
    'author': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
    'company': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
    'maintainer': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
    'website': 'https://www.ventax.net.do',
    'images': ['static/description/banner.jpg'],
    'license': 'AGPL-3',
    'depends': ['base', 'point_of_sale', 'pos_restaurant'],
    'data': [
        'views/res_config_settings_views.xml',
    ],
    'assets': {
        'point_of_sale._assets_pos': [
            'table_reservation_in_pos/static/src/xml/*',
            'table_reservation_in_pos/static/src/js/*',
            'table_reservation_in_pos/static/src/scss/*',
        ],
    },
    'installable': True,
    'auto_install': False,
    'application': False,
}
