# -*- coding: utf-8 -*-

from odoo import models, fields, _
from ..netvux_api import NETVUXApi
from odoo.exceptions import ValidationError
import requests


class ECFSettings(models.Model):
    _name = 'ecf.settings'
    _description = 'Electronic Vouchers Configuration'

    name = fields.Char(required=True)
    environment = fields.Selection([
        ('CerteCF', 'Certification'),
        ('TesteCF', 'Pre-certification'),
        ('eCF', "Production"),
    ], required=True, copy=False, default="TesteCF")    
    user = fields.Char(required=False)
    key = fields.Char(required=True)
    company_id = fields.Many2one("res.company", string="Company", ondelete='cascade', readonly=True,
                                 default=lambda self: self.env.company)
    rnc = fields.Char(related="company_id.vat")

    def action_verify(self):
        self.ensure_one()
        netvux_api = NETVUXApi(self)

        try:
            kernel = netvux_api.authentication()
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'type': 'info',
                    'sticky': False,
                    'message': "%s" % kernel,
                }
            }

        except requests.exceptions.MissingSchema:
            raise ValidationError(_("Wrong external service URL"))

        except requests.exceptions.ConnectionError:
            raise ValidationError(_("Check you connection"))
