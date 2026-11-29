# -*- coding: utf-8 -*-

from odoo import models, api, fields, _


class AccountMoveReversal(models.TransientModel):
    _inherit = "account.move.reversal"

    def reverse_moves(self):
        refund_method = self.refund_method

        res = super(AccountMoveReversal, self.with_context(
                propagate_refund_method=refund_method,
        )).reverse_moves()
        if isinstance(res, dict):
            move = self.env['account.move']
            if 'res_id' in res:
                inv_obj = move.search([('id', '=', res['res_id'])])
            elif res['domain']:
                for d in res['domain']:
                    if d[0] == 'id':
                        inv_obj = move.search([('id', '=', d[2][0])])
                        break

            if inv_obj:
                active_id = self._context['active_id']
                move_active = self.env['account.move'].search([('id', '=', active_id)])

                vals = {
                    'l10n_do_ecf_modification_code': self.l10n_do_ecf_modification_code,
                    'invoice_payment_term_id': move_active.invoice_payment_term_id.id,
                }

                inv_obj.write(vals)

                if refund_method in ('cancel', 'modify'):
                    inv_obj.ecf_id.action_gen_xml()

        return res
