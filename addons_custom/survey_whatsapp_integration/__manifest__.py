# -*- coding: utf-8 -*-
#############################################################################
#
#    VentaX - partnership VentaX - partnership Cybrosys Pvt. Ltd.
#
#    Copyright (C) 2023-TODAY VentaX - partnership VentaX - partnership Cybrosys(<https://ventax.armultis.com>)
#    Author: Farhana Jahan PT(ventax@armultis.com)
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
#############################################################################
{
    'name': 'Survey Whatsapp Integration',
    'version': '16.0.1.0.0',
    'category': 'Extra Tools',
    'summary': """Send survey link through whatsapp.""",
    'description': 'This module allows users to send link and'
                   ' other details about survey through whatsapp.',
    'author': 'VentaX - partnership Cybrosys',
    'company': 'VentaX - partnership Cybrosys',
    'maintainer': 'VentaX - partnership Cybrosys',
    'website': "https://ventax.armultis.com",
    'depends': ['survey'],
    'data': ['security/survey_whatsapp_integration_groups.xml',
             'security/ir.model.access.csv',
             'views/survey_survey_views.xml',
             'views/configuration_manager_views.xml',
             'views/whatsapp_message_views.xml',
             'views/survey_whatsapp_integration_menu.xml',
             'wizard/survey_whatsapp_views.xml',
             'wizard/whatsapp_authenticate_views.xml',
             ],
    'images': ['static/description/banner.jpg'],
    'license': 'AGPL-3',
    'installable': True,
    'auto_install': False,
    'application': False,
}
