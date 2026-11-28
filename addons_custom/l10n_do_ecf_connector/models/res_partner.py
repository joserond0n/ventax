# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from ..netvux_api import NETVUXApi
import json
import logging
_logger = logging.getLogger(__name__)


class Partner(models.Model):
    _inherit = "res.partner"

    res_municipality_id = fields.Many2one('res.municipality', 'Municipality', domain="[('state_id', '=', state_id)]")
    use_url = fields.Boolean()
    url_reception = fields.Char()
    url_acceptance = fields.Char()
    url_optional = fields.Char()

    @api.onchange("res_municipality_id")
    def onchange_municipality(self):
        self.city = self.res_municipality_id.name

    def action_update_route_reception(self):
        if not self.use_url:
            return

        ceconfig = self.env.company.ecf_config or self.env.company.parent_id.ecf_config
        netvux_api = NETVUXApi(ceconfig)
        kernel = netvux_api.authentication()
        if not isinstance(kernel, dict):
            _logger.info(kernel)
            return

        response, vals = netvux_api.request_service_by_rnc(self.vat, kernel)
        if response.status_code == 200:
            vals = json.loads(response.text)
            if vals:
                self.write({"url_reception": vals[0].get('urlRecepcion'),
                           "url_acceptance": vals[0].get('urlAceptacion'),
                            })
