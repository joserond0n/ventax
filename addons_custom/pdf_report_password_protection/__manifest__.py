# -*- coding: utf-8 -*-
#############################################################################
#
#    VentaX - partnership VentaX - partnership Cybrosys Pvt. Ltd.
#
#    Copyright (C) 2024-TODAY VentaX - partnership VentaX - partnership Cybrosys(<https://ventax.armultis.com>)
#    Author: VentaX - partnership Cybrosys(<https://ventax.armultis.com>)
#
#    You can modify it under the terms of the GNU AFFERO
#    GENERAL PUBLIC LICENSE (AGPL v3), Version 3.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU AFFERO GENERAL PUBLIC LICENSE (AGPL v3) for more details
#
#    You should have received a copy of the GNU AFFERO GENERAL PUBLIC LICENSE
#    (AGPL v3) along with this program.
#    If not, see <http://www.gnu.org/licenses/>.
#
#############################################################################
{
    'name': 'Password protection in PDF Reports',
    'version': '16.0.1.0.0',
    'category': 'Tools',
    'summary': 'This module adds password protection to PDF reports.',
    'description': 'This module adds functionality for password protecting PDF '
                   'reports in VentaX. It allows users to set a password for '
                   'generated PDF documents, enhancing document security. ',
    'author': 'VentaX - partnership Cybrosys',
    'company': 'VentaX - partnership Cybrosys',
    'maintainer': 'VentaX - partnership Cybrosys',
    'website': "https://ventax.armultis.com",
    'depends': ['base', 'web'],
    'data': ['views/ir_actions_report_views.xml'],
    'images': [
        'static/description/banner.png'
    ],
    'license': 'AGPL-3',
    'installable': True,
    'auto_install': False,
    'application': False,
}
