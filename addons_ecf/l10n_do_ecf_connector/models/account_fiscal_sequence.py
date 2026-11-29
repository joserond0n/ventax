# -*- coding: utf-8 -*-

from odoo import api, fields, models, _


class AccountFiscalSequence(models.Model):
    _inherit = "account.fiscal.sequence"

    # Response DGII
    xml_file = fields.Binary(string="XML File", attachment=True, copy=False)
    xml_file_name = fields.Char(string="Nombre Archivo XML", copy=False)
    message_detail_dgii = fields.Text(string="Message Detail DGII", copy=False)

    end_fiscal_number = fields.Char(compute="_compute_next_fiscal_number")

    def _compute_next_fiscal_number(self):
        super()._compute_next_fiscal_number()
        for seq in self:
            seq.end_fiscal_number = "%s%s" % (
                seq.fiscal_type_id.doc_code_prefix,
                str(seq.sequence_end).zfill(seq.sequence_id.padding),
            )
