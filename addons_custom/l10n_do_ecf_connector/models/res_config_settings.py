# -*- coding: utf-8 -*-

from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    l10n_do_netvux_test_env = fields.Boolean(related='company_id.l10n_do_netvux_test_env', readonly=False)
