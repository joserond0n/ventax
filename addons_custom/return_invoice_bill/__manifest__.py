# -*- coding: utf-8 -*-
##############################################################################
#
#    VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2024-TODAY VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Technologies(<https://www.ventax.net.do>)
#    Author: VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions(<https://www.ventax.net.do>)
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
##############################################################################
{
    "name": "Automated Credit/Debit Note Generation from Return Picking",
    "version": "17.0.1.0.1",
    "category": "Sales",
    "summary": "For creating credit note and debit note while picking.",
    "description": "We can create credit note or debit note while return the"
    " picking by using this module in VentaX 17. ",
    "author": "VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions",
    "company": "VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions",
    "maintainer": "VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions",
    "website": "https://www.ventax.net.do",
    "depends": ["sale_management", "stock", "purchase"],
    "data": [
        "security/ir.model.access.csv",
        "views/stock_picking_views.xml",
        "views/stock_return_picking_views.xml",
        "wizard/return_move_views.xml",
    ],
    "images": ["static/description/banner.jpg"],
    "license": "AGPL-3",
    "installable": True,
    "auto_install": False,
    "application": False,
}
