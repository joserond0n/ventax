# -*- coding: utf-8 -*-
from odoo import models, fields, api, _


class ResCompany(models.Model):
    _inherit = 'res.company'

    commercial_name = fields.Char("Commercial Name")
    ecf_config = fields.Many2one('ecf.settings', string='Electronic Voucher Setting')
    situation_in_contingency = fields.Boolean()
    l10n_do_netvux_test_env = fields.Boolean(
        string='NETVUX test environment',
        help='Enable the usage of test credentials',
        default=False)
