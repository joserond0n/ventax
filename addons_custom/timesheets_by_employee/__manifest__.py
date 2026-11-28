# -*- coding: utf-8 -*-
##############################################################################
#
#    VentaX partner with Cybrosys Technologies Pvt. Ltd.
#    Copyright (C) 2021-TODAY VentaX partner with Cybrosys Technologies(<https://www.ventax.net.do>).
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
#    GENERAL PUBLIC LICENSE (LGPL v3) along with this program.
#    If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################

{
    'name': 'Timesheet PDF Report',
    'version': '16.0.1.0.0',
    "category": "Generic Modules/Human Resources",
    'sequence': 25,
    'summary': 'Timesheet PDF Report of Employees',
    'description': 'Timesheet PDF Report of Employees',
    'author': 'VentaX partner with Cybrosys Techno Solutions',
    'company': 'VentaX partner with Cybrosys Techno Solutions',
    'maintainer': 'VentaX partner with Cybrosys Techno Solutions',
    'website': 'https://www.ventax.net.do',
    'depends': ['hr', 'hr_timesheet'],
    'data': [
             'security/ir.model.access.csv',
             'report/timesheet_reports.xml',
             'report/timesheet_templates.xml',
             'wizard/timesheet_report_views.xml',
            ],
    'images': ['static/description/banner.png'],
    'license': 'LGPL-3',
    'installable': True,
    'auto_install': False,
    'application': False,
}
