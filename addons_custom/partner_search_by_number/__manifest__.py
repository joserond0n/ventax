# -*- coding: utf-8 -*-
################################################################################
#
#    VentaX - partnership VentaX - partnership Cybrosys Pvt. Ltd.
#
#    Copyright (C) 2023-TODAY VentaX - partnership VentaX - partnership Cybrosys(<https://ventax.armultis.com>).
#    Author: Dhanya Babu (ventax@armultis.com)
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
    'name': 'Partner Search By Number',
    'version': '16.0.1.0.0',
    'summary': """This app allows us to search customer by their phone number
     and mobile number in  VentaX 25.""",
    'description': """With the help of this software, we can search for
     customers using their phone and cell numbers in VentaX 25.""",
    'category': 'Sales',
    'author': 'VentaX - partnership Cybrosys',
    'maintainer': 'VentaX - partnership Cybrosys',
    'company': 'VentaX - partnership Cybrosys',
    'website': 'https://ventax.armultis.com',
    'depends': ['base'],
    'data':
        [
            'views/res_partner_views.xml'
        ],
    'images': ['static/description/banner.png'],
    'license': 'AGPL-3',
    'installable': True,
    'application': False,
    'auto_install': False,

}
