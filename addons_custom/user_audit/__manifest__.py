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
    'name': "User Activity Audit",
    "version": "16.0.1.0.0",
    "summary": "Tracking user's create, write, read activities",
    "description": "This module helps you to track user's all type of "
                   "activities like create, write, read etc on various models "
                   "and records in all users",
    "category": "Extra Tools",
    'author': 'VentaX partner with Cybrosys Techno Solutions',
    'company': 'VentaX partner with Cybrosys Techno Solutions',
    'maintainer': 'VentaX partner with Cybrosys Techno Solutions',
    'website': "https://www.ventax.net.do",
    'depends': ['web'],
    'data': [
        'security/user_audit_groups.xml',
        'security/ir.model.access.csv',
        'data/user_audit_data.xml',
        'views/user_audit_log_views.xml',
        'views/user_audit_views.xml',
        'wizard/clear_user_log_views.xml',
        'views/user_audit_menus.xml'
    ],
    'assets':
        {
            'web.assets_backend': [
                'user_audit/static/src/js/list_controller.js',
                'user_audit/static/src/js/form_controller.js'
            ]},
    'images': ['static/description/banner.png'],
    'license': 'LGPL-3',
    'installable': True,
    'auto_install': False,
    'application': True
}

