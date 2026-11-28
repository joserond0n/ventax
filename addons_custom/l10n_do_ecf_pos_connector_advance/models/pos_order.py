# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
import logging
_logger = logging.getLogger(__name__)


class PosOrder(models.Model):
    _inherit = "pos.order"

    ecf_id = fields.Many2one(related='account_move.ecf_id', string='ECF Document', copy=False)
    l10n_do_ecf_send_state = fields.Selection(related='account_move.l10n_do_ecf_send_state', string='DGII State',
                                              store=True, copy=False, readonly=True)

    # QR
    l10n_do_ecf_security_code = fields.Char(string="e-CF Security Code", related="account_move.l10n_do_ecf_security_code")
    l10n_do_ecf_sign_date = fields.Char(string="e-CF Sign Date", related="account_move.l10n_do_ecf_sign_date")
    l10n_do_electronic_stamp = fields.Text(string="Electronic Stamp", related="account_move.l10n_do_electronic_stamp")
    QR_code = fields.Binary(string="Code QR", related="account_move.QR_code")
