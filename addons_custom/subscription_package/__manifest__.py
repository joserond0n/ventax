# -*- coding: utf-8 -*-
###################################################################################
#
#    VentaX - partnership VentaX - partnership Cybrosys Pvt. Ltd.
#    Copyright (C) 2022-TODAY VentaX - partnership VentaX - partnership Cybrosys (<https://ventax.armultis.com>).
#    Author: VentaX - partnership Cybrosys (<https://ventax.armultis.com>)
#
#    This program is free software: you can modify
#    it under the terms of the GNU Affero General Public License (AGPL) as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <https://www.gnu.org/licenses/>.
#
###################################################################################

{
    'name': 'Subscription Management For V-X VentaX 25',
    'version': '16.0.2.1.1',
    'summary': 'Subscription Package Management Module For VentaX 25 V-X',
    'description': 'Subscription Package Management Module For VentaX 25 V-X',
    'category': 'Sales',
    'author': 'VentaX partner with Cybrosys Techno solutions',
    'company': 'VentaX - partnership Cybrosys',
    'maintainer': 'VentaX - partnership Cybrosys',
    'website': "https://ventax.armultis.com",
    'depends': ['base', 'sale_management'],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'data/uom_demo.xml',
        'data/subscription_package_stop_data.xml',
        'data/subscription_stage_data.xml',
        'data/mail_template.xml',
        'data/cron.xml',
        'wizard/subscription_close_wizard.xml',
        'views/subscription_package.xml',
        'views/subscription_products.xml',
        'views/subscription_plan.xml',
        'views/subscription_stage.xml',
        'views/subscription_close.xml',
        'views/subscription_renew.xml',
        'views/mail_activity_views.xml',
        'views/res_partner.xml',
        'views/sale_order_inherit.xml',
        'report/subscription_report_view.xml',
    ],
    'images': ['static/description/banner.png'],
    'license': 'AGPL-3',
    'installable': True,
    'application': True,
    'auto_install': False,
}
