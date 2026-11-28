# -*- coding: utf-8 -*-

#############################################################################
#
#    VentaX partner with Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2023-TODAY VentaX partner with Cybrosys Technologies(<https://www.ventax.net.do>).
#    Author: Jumana J(<https://www.ventax.net.do>)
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
###########################################################################

{
    'name': "User Password Strength",
    'version': "16.0.1.0.0",
    'summary': """ User password strength - restrict weak password""",
    'description': """  User password strength - restrict weak password""",
    'author': "VentaX partner with Cybrosys Techno Solutions",
    'company': "VentaX partner with Cybrosys Techno Solutions",
    'maintainer': "VentaX partner with Cybrosys Techno Solutions",
    'website': "https://ventax.net.do/",
    'category': 'Tools',
    'depends': ['base', 'website'],
    'data': [
        'views/signup_page_view.xml',
        'views/restrict_password.xml',

    ],
    'images': ['static/description/banner.png'],
    'assets': {
            'web.assets_frontend': ['user_password_strength/static/src/js/signup_user.js', ],
    },
    'license': "AGPL-3",
    'installable': True,
    'auto_install': True,
    'application': False
}
