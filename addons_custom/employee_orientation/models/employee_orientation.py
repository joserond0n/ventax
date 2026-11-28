# -*- coding: utf-8 -*-
#############################################################################
#
#    VentaX - partnership VentaX - partnership Cybrosys Pvt. Ltd.
#
#    Copyright (C) 2019-TODAY VentaX - partnership VentaX - partnership Cybrosys(<https://ventax.armultis.com>).
#    Author: Anusha @cybrosys(ventax@armultis.com)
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
from odoo import api, fields, models, _


class Orientacion(models.Model):
    _name = 'employee.orientation'
    _description = "Orientacion De Empleado"
    _inherit = 'mail.thread'

    name = fields.Char(string='Orientacion De Empleado', readonly=True, default=lambda self: _('New'))
    employee_id = fields.Many2one('hr.employee', string='Employee', required=True)
    department_id = fields.Many2one('hr.department', string='Departamento', related='employee_id.department_id',
                                    required=True)
    date = fields.Datetime(string="Date")
    responsible_user_id = fields.Many2one('res.users', string='Responsable User')
    employee_company_id = fields.Many2one('res.company', string='Company', required=True,
                                          default=lambda self: self.env.user.company_id)
    parent_id = fields.Many2one('hr.employee', string='Manager', related='employee_id.parent_id')
    job_id = fields.Many2one('hr.job', string='Titulo Trabajo', related='employee_id.job_id',
                             domain="[('department_id', '=', department_id)]")
    orientation_id = fields.Many2one('orientation.checklist', string='Plan De Orientaciones',
                                     domain="[('checklist_department_id','=', department_id)]", required=True)
    note = fields.Text('Description')
    orientation_request_ids = fields.One2many('orientation.request', 'request_orientation_id', string='Solicitud De Orientacion')
    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirm', 'Confirmed'),
        ('cancel', 'Canceled'),
        ('complete', 'Completed'),
    ], string='Status', readonly=True, copy=False, index=True, track_visibility='onchange', default='draft')

    def confirm_orientation(self):
        self.write({'state': 'confirm'})
        for values in self.orientation_id.checklist_line_ids:
            self.env['orientation.request'].create({
                'request_name': values.line_name,
                'request_orientation_id': self.id,
                'partner_id': values.responsible_user_id.id,
                'request_date': self.date,
                'employee_id': self.employee_id.id,
            })

    def cancel_orientation(self):
        for request in self.orientation_request_ids:
            request.state = 'cancel'
        self.write({'state': 'cancel'})

    def complete_orientation(self):
        force_complete = False
        for request in self.orientation_request_ids:
            if request.state == 'new':
                force_complete = True
        if force_complete:
            return {
                'name': 'Complete Orientacion',
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'orientation.force.complete',
                'type': 'ir.actions.act_window',
                'context': {'default_orientation_id': self.id},
                'target': 'new',
            }
        self.write({'state': 'complete'})

    @api.model
    def create(self, vals):
        vals['name'] = self.env['ir.sequence'].next_by_code('employee.orientation')
        result = super(Orientacion, self).create(vals)
        return result
