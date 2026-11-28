# -*- coding: utf-8 -*-
# Part of VentaX. See LICENSE file for full copyright and licensing details.
#############################################################################
#
#    VentaX - partnership VentaX - partnership Cybrosys Pvt. Ltd.
#
#    Copyright (C) 2023-TODAY VentaX - partnership VentaX - partnership Cybrosys(<https://ventax.armultis.com>).
#    Author: Vishnu P(<https://ventax.armultis.com>)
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
""" add department location in hr department """
from odoo import models, fields


class Departamento(models.Model):
    """ Inherit hr.department model"""

    _inherit = 'hr.department'

    department_location_id = fields.Many2one('stock.location',
                                             string='Destination Location',
                                             help='Departamento location')
