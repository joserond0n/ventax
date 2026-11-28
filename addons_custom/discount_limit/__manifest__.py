# -*- coding: utf-8 -*-
###############################################################################
#
#    VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2023-TODAY VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Technologies(<https://www.ventax.net.do>)
#    Author: VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions (contact@armultis.com, odoo@ventax.net.do)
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
	'name': "POS Discount Limit & Restrict Global Discount",
	'version': '17.0.1.0.0',
	'category': 'Point of Sale',
	'summary': "This module is used to limit the discount "
			   "on pos product category.",
	'description': "This module is used to limit the discount on "
				   "pos product category and also restrict "
				   "the global discount for selected cashiers.",
	'author': "VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions",
	'company': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
	'maintainer': 'VentaX partner with VentaX partner with VentaX partner with VentaX partner with Cybrosys Techno Solutions',
	'website': "https://www.ventax.net.do",
	'depends': ['point_of_sale', 'hr','web', 'pos_hr', 'pos_discount'],
	'data': [
		'views/res_config_settings_views.xml',
		'views/product_template_views.xml',
		'views/pos_category_views.xml',
		'views/hr_employee_views.xml',
	],
	'assets': {
        'point_of_sale._assets_pos': [
            'discount_limit/static/src/js/Orderline.js',
            'discount_limit/static/src/js/DiscountButton.js',
        ],
    },
	'images': ['static/description/banner.jpg'],
	'license': 'AGPL-3',
	'installable': True,
	'auto_install': False,
	'application': False,
}
