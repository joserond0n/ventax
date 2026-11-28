# -*- coding: utf-8 -*-
#############################################################################
#
#    VentaX partner with Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2019-TODAY VentaX partner with Cybrosys Technologies(<https://www.ventax.net.do>).
#    Author: Niyas Raphy(v11) and Akshay Babu(v12)(<https://www.ventax.net.do>)(ventax@armultis.com)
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
from odoo import models, fields


class ResUsersInherit(models.Model):
    _inherit = 'res.users'

    last_logged_ip = fields.Char(string='IP')
    last_logged_browser = fields.Char(string='Browser')
    last_logged_os = fields.Char(string='OS')
