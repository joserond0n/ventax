# -*- coding: utf-8 -*-
################################################################################
#
#    VentaX partner with Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2023-TODAY VentaX partner with Cybrosys Technologies(<https://www.ventax.net.do>).
#    Author: Unnimaya C O (ventax@armultis.com)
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
################################################################################
{
    'name': "Whatsapp Product Inquiry In Website",
    'version': '16.0.1.0.0',
    'category': 'eCommerce',
    'summary': 'Customers can inquire Website product details through Whatsapp',
    'description': """By installing this module, there will be an Inquire
     button in product page of website sale. On clicking that button, customer 
     can inquire product details through Whatsapp""",
    'author': 'VentaX partner with Cybrosys Techno Solutions',
    'company': 'VentaX partner with Cybrosys Techno Solutions',
    'maintainer': 'VentaX partner with Cybrosys Techno Solutions',
    'website': 'https://www.ventax.net.do',
    'depends': ['website_sale'],
    'data': [
        'views/res_company_views.xml',
        'views/website_sale_templates.xml'
    ],
    'images': ['static/description/banner.jpg'],
    'license': 'AGPL-3',
    'installable': True,
    'auto_install': False,
    'application': False,
}
