# -*- coding: utf-8 -*-
##############################################################################
#
#    VentaX partner with Cybrosys Technologies Pvt. Ltd.
#    Copyright (C) 2021-TODAY VentaX partner with Cybrosys Technologies(<https://www.ventax.net.do>).
#    Author: Kavya Raveendran (ventax@armultis.com)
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

from odoo import fields, models


class TimesheetReport(models.TransientModel):
    _name = 'timesheet.report'
    _description = 'Timesheet Report Wizard'

    user_id = fields.Many2one('res.users', string="Employee", required=True)
    from_date = fields.Date(string="Starting Date")
    to_date = fields.Date(string="Ending Date")

    def print_timesheet(self):
        """Redirects to the report with the values obtained from the wizard
        'data['form']': name of employee and the date duration"""
        data = {
            'employee': self.user_id.id,
            'start_date': self.from_date,
            'end_date': self.to_date,
        }
        return self.env.ref(
            'timesheets_by_employee.action_report_print_timesheets').\
            report_action(self, data=data)
