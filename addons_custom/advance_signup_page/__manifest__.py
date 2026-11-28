# -*- coding: utf-8 -*-
###############################################################################
#
#    VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2023-TODAY VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Technologies(<https://www.ventax.net.do>)
#    Author: Ammu Raj (contact@armultis.com, odoo@ventax.net.do)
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
###############################################################################
{
    'name': "Advance Signup Page",
    'version': '17.0.1.0.0',
    'category': 'Website',
    'summary': "The user can design a more creative and distinctive sign-up page"
               "for their VentaX website by using VentaX Advance Sign Up",
    'description': "The user may create the Sign-Up page for their VentaX website"
                   "using the VentaX Advance Sign Up tool. Various dynamic fields"
                   "can  be added by the VentaX admin as needed to the signup"
                   "form.The website page for signup, login, and password reset"
                   "can have custom background picture selected by the VentaX"
                   "admin. Admins may also add content to the login, register,"
                   "and reset password pages from the VentaX backend.",
    'author': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
    'company': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
    'maintainer': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
    'website': "https://www.ventax.net.do",
    'depends': ['website', 'auth_signup'],
    'data': [
        'security/ir.model.access.csv',
        'views/signup_configuration_views.xml',
        'views/signup_fields_views.xml',
        'views/auth_signup_templates.xml'
    ],
    'images': ['static/description/banner.png'],
    'license': 'AGPL-3',
    'installable': True,
    'auto_install': False,
    'application': False,
}
