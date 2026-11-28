# -*- coding: utf-8 -*-
################################################################################
#
#    VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2024-TODAY VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Technologies(<https://www.ventax.net.do>).
#    Author: Ajith V (contact@armultis.com, odoo@ventax.net.do)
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
################################################################################
{
    "name": "Fleet Dashboard",
    "version": "17.0.1.0.0",
    "category": "Industries,Productivity",
    "summary": """User can analyse the fleet module in easy ways """,
    "description": """In this module can see all tha data related to the fleet 
     module. Flee dashboard contain the graphical representation of the odometer
     values, service cost, vehicle status and service types""",
    "author": "VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions",
    "company": "VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions",
    "maintainer": "VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions",
    "website": "https://www.ventax.net.do",
    "depends": ["base", "hr", "fleet"],
    "data": ["views/fleet_advanced_dashboard_menus.xml"],
    "assets": {
        "web.assets_backend": [
            "fleet_advanced_dashboard/static/src/xml/fleet_dashboard_templates.xml",
            "fleet_advanced_dashboard/static/src/js/fleet_dashboard.js",
            "https://www.gstatic.com/charts/loader.js",
            "fleet_advanced_dashboard/static/src/css/fleet_dashboard.css"
        ],
    },
    "images": ["static/description/banner.jpg"],
    "license": "AGPL-3",
    "installable": True,
    "auto_install": False,
    "application": False,
}
