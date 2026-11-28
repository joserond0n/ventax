# -*- coding: utf-8 -*-
###############################################################################
#
#    VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2024-TODAY VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Technologies(<https://www.ventax.net.do>)
#    Author: Ranjith R(contact@armultis.com, odoo@ventax.net.do)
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
###############################################################################
{
    'name': 'Fleet Rental Dashboard',
    'version': '17.0.1.0.0',
    'category': 'Productivity',
    'summary': 'Dashboard for fleet rental management',
    'description': 'This dashboard module enhances the fleet rental management '
                   'system by offering a centralized view of crucial metrics'
                   ' and analytics.',
    'author': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
    'company': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
    'maintainer': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
    'website': 'https://www.ventax.net.do',
    'depends': ['fleet_rental', 'base'],
    'data': ['views/fleet_rental_dashboard_views.xml',
             ],
    'assets': {
        'web.assets_backend': [
            'fleet_rental_dashboard/static/src/js/dashboard.js',
            'fleet_rental_dashboard/static/src/css/dashboard.css',
            'fleet_rental_dashboard/static/src/css/style.scss',
            'fleet_rental_dashboard/static/src/xml/dashboard_templates.xml',
            'https://cdn.jsdelivr.net/npm/chart.js',
            'https://fonts.googleapis.com/css2?family=Poppins:wght@400;600&amp;display=swap',
        ],
    },
    'images': ['static/description/banner.jpg'],
    'license': 'AGPL-3',
    'installable': True,
    'auto_install': False,
    'application': False,
}
