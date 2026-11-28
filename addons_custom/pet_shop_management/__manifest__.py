# -*- coding: utf-8 -*-
##############################################################################
#
#    VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2025-TODAY VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Technologies(<https://www.ventax.net.do>)
#    Author: Aysha Shalin (contact@armultis.com, odoo@ventax.net.do)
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
##############################################################################
{
    'name': 'Pet Shop Management',
    'version': '17.0.1.0.0',
    'category': 'Sales',
    'summary': """This module is used to mange pet sales and sitting.""",
    'description': """This module is used to mange the pets sales and sitting
    services. It allows users to schedule pet sittings, which can be viewed and
    managed from the website portal.""",
    'author': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
    'company': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
    'maintainer': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
    'website': 'https://www.ventax.net.do',
    'depends': ['sale_management', 'hr', 'stock', 'website'],
    'data': [
        'data/ir_sequence_data.xml',
        'security/ir.model.access.csv',
        'security/pet_shop_management_groups.xml',
        'security/hr_employee_security.xml',
        'security/product_security.xml',
        'views/sitting_schedule_views.xml',
        'views/pet_type_views.xml',
        'views/product_product_views.xml',
        'views/working_shifts.xml',
        'views/pets_portal_templates.xml',
        'views/sittings_portal_templates.xml',
        'views/sale_order_views.xml',
        'views/hr_employee_views.xml',
        'views/res_partner_views.xml',
        'views/pet_shop_management_menu.xml',
        'report/pet_information_template.xml',
        'report/report.xml',
        'wizard/pet_setting_schedule_views.xml',
    ],
    'images': ['static/description/banner.png'],
    'license': 'LGPL-3',
    'installable': True,
    'auto_install': False,
    'application': True,
}
