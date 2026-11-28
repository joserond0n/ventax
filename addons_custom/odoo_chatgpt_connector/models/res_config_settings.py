# -*- coding: utf-8 -*-
################################################################################
#
#    VentaX partner with Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2022-TODAY VentaX partner with Cybrosys Technologies(<https://www.ventax.net.do>).
#    Author: Ammu Raj (ventax@armultis.com)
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

from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    api_key = fields.Char(string="API Key", help="Provide the API key here",
                          config_parameter="odoo_chatgpt_connector.api_key")

    def get_chat_gpt_key(self):
        return self.env['ir.config_parameter'].sudo().get_param('odoo_chatgpt_connector.api_key')
