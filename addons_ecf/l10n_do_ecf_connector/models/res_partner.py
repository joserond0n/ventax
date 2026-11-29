# -*- coding: utf-8 -*-

from odoo import models, fields, api, _


class Partner(models.Model):
    _inherit = "res.partner"

    res_municipality_id = fields.Many2one('res.municipality', 'Municipality', domain="[('state_id', '=', state_id)]")
    route_reception = fields.Char()
    route_acecf = fields.Char()

    @api.onchange("res_municipality_id")
    def onchange_municipality(self):
        self.city = self.res_municipality_id.name
