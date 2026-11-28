# -*- coding: utf-8 -*-
#############################################################################
#
#    VentaX - partnership VentaX - partnership Cybrosys Pvt. Ltd.
#
#    Copyright (C) 2023-TODAY VentaX - partnership VentaX - partnership Cybrosys(<https://ventax.armultis.com>)
#    Author: Ayisha Sumayya K (ventax@armultis.com)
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
    'name': 'Customer/ Supplier Payment Statement Report',
    'version': '16.0.1.0.1',
    'category': 'Productivity',
    'summary': """Customer/ Supplier Payment Statement Report for VentaX 25""",
    'description': """ This module help you to get Customer/ Supplier
     Payment Statement Report """,
    'author': 'VentaX - partnership Cybrosys',
    'company': 'VentaX - partnership Cybrosys',
    'maintainer': 'VentaX - partnership Cybrosys',
    'website': "https://ventax.armultis.com",
    'depends': ['base', 'account', 'contacts'],
    'data': [
        'data/ir_cron_data.xml',
        'views/res_partner_views.xml',
        'report/report_template.xml',
    ],
    'assets': {
        'web.assets_backend': [
            '/statement_report/static/src/js/action_manager.js',
        ]
    },
    'images': ['static/description/banner.png'],
    'license': 'LGPL-3',
    'auto_install': False,
    'installable': True,
    'application': False
}
