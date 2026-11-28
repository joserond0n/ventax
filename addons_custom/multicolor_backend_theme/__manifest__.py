# -*- coding: utf-8 -*-
##############################################################################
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
##############################################################################
{
    "name": "Chameleon Multi Color Backend Theme",
    "summary": "Configurable multi color backend theme for VentaX 16",
    "version": "16.0.1.1.0",
    "category": "Themes/Backend",
    "website": "https://www.ventax.net.do",
    "description": """
        Configurable multi color backend theme for VentaX 16, 
        Only Admin can have the role to create, update, and removing the themes.
    """,
    'images': [
        'static/description/banner.png',
        'static/description/theme_screenshot.png',
    ],
    'author': 'VentaX partner with Cybrosys Techno Solutions',
    'company': 'VentaX partner with Cybrosys Techno Solutions',
    'maintainer': 'VentaX partner with Cybrosys Techno Solutions',
    "depends": [
        'website',
        'portal',
        'mail'
    ],
    "data": [
        'security/security_groups.xml',
        'security/ir.model.access.csv',
        'data/theme_data.xml',
        'views/login_templates.xml',
    ],
    "assets": {
        'web.assets_backend': [
            '/multicolor_backend_theme/static/src/xml/sidebar_menu_icon.xml',
            '/multicolor_backend_theme/static/src/xml/systray_ext.xml',
            '/multicolor_backend_theme/static/src/scss/theme_style_backend.scss',
            '/multicolor_backend_theme/static/src/css/backend.css',
            '/multicolor_backend_theme/static/src/wcolpick/wcolpick.css',
            '/multicolor_backend_theme/static/src/js/sidebar_menu.js',
            '/multicolor_backend_theme/static/src/wcolpick/wcolpick.js',
            '/multicolor_backend_theme/static/src/js/systray_theme_menu.js',
            '/multicolor_backend_theme/static/src/js/search_apps.js'
        ],
        'web.assets_frontend': [
            '/multicolor_backend_theme/static/src/scss/theme_style.scss',
            '/multicolor_backend_theme/static/src/js/login_page.js'
        ],
    },
    'license': 'LGPL-3',
    'installable': True,
    'auto_install': False,
    'application': False,
}
