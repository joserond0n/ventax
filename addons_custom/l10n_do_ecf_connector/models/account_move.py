# -*- coding: utf-8 -*-
from odoo import api, fields, models, _, Command
from odoo.exceptions import UserError, ValidationError, RedirectWarning
from ..netvux_api import NETVUXApi
import logging

_logger = logging.getLogger(__name__)


class AccountMove(models.Model):
    _inherit = "account.move"

    ecf_id = fields.Many2one('ecf.document', string='ECF Document', copy=False, readonly=True)
    is_rfce = fields.Boolean(related='ecf_id.is_rfce', string="Is RFCE")
    l10n_do_ecf_send_state = fields.Selection(related='ecf_id.l10n_do_ecf_send_state', string='ECF State',
                                              tracking=True, store=True, copy=False, readonly=True)
    l10n_do_message_detail = fields.Text(string="Detalle del Mensaje", related="ecf_id.message_detail_dgii")
    l10n_do_ecf_security_code = fields.Char(string="e-CF Security Code", related="ecf_id.l10n_do_ecf_security_code")
    l10n_do_ecf_sign_date = fields.Char(string="e-CF Sign Date", related="ecf_id.l10n_do_ecf_sign_date")
    l10n_do_electronic_stamp = fields.Text(string="Electronic Stamp", related="ecf_id.l10n_do_electronic_stamp")
    l10n_do_ecf_date_modification = fields.Date(string="e-CF Date Modification")
    QR_code = fields.Binary(string="Code QR", related="ecf_id.QR_code")
    sequence_used = fields.Boolean(related="ecf_id.sequence_used", string="Sequence Used")
    xml_file = fields.Binary("XML File", related="ecf_id.xml_file")
    netvux_warning_message = fields.Html(related="ecf_id.netvux_warning_message")
    count_document_related = fields.Float(compute="_compute_count_document_related")

    # MensajeReceptor
    state_inv_supplier = fields.Selection(
        [('1', 'Aceptado'),
         ('2', 'Rechazado'),
         ], string="Respuesta cliente", default="1")
    reject_reason = fields.Text()

    # Commercial Approved
    l10n_do_acecf_send_state = fields.Selection(selection=[('pending', 'Pending'),
                                                           ('accepted', 'Accepted'),
                                                           ('reject', 'Reject')], tracking=True)
    xml_commercial_approval_file = fields.Binary(attachment=True, copy=False,
                                                 string="Commercial Approval File",
                                                 help="This field holds the XML file generated and signed by system")
    xml_commercial_approval_file_name = fields.Char("Name of XML Commercial Approval File")
    xml_dgii_acecf_file = fields.Binary(string="XML ACECF DGII File", attachment=True, copy=False)
    xml_dgii_acecf_file_name = fields.Char(string="Nombre Archivo XML", copy=False)
    message_detail_dgii_acecf = fields.Text(string="Message Detail DGII ACECF", copy=False)

    # === COMPUTE METHODS ===#

    def _compute_count_document_related(self):
        count = self.env["ecf.document"].search_count([('invoice_id', 'in', self.ids)])
        self.count_document_related = count

    @api.depends("company_id", "company_id.l10n_do_ecf_issuer", "company_id.situation_in_contingency")
    def _compute_company_in_contingency(self):
        for invoice in self:
            ecf_invoices = self.search([("is_ecf_invoice", "=", True)], limit=1)
            invoice.l10n_do_company_in_contingency = bool(
                ecf_invoices and invoice.company_id.situation_in_contingency
            )

    # ===== BUTTONS =====

    def action_send_to_netvux(self):
        invoices = self._l10n_do_check_moves_for_send()
        for move in invoices.filtered(lambda x: x.l10n_do_ecf_send_state == 'to_send'):
            move.ecf_id.action_send_to_netvux()

    def action_recreate_xml(self):
        self.ecf_id.action_recreate_xml()

    def action_request_state_to_netvux(self):
        invoices = self._l10n_do_check_moves_for_send()
        for move in invoices:
            if move.ecf_id.xml_file:
                move.ecf_id.action_request_state_to_netvux()
            else:
                raise UserError(_('Must be a xml file.'))

    def button_draft(self):
        if self.l10n_latam_country_code == "DO" and self.l10n_latam_use_documents:
            if self.ecf_id and self.l10n_do_ecf_send_state in ['delivered_accepted', 'conditionally_accepted', 'delivered_pending']:
                if not self._context.get("cancelled_by_dgii", False):
                    raise UserError("No puede establecer a borrador una factura enviada y aceptada por DGII.")
            elif self.ecf_id and self.l10n_do_ecf_send_state in ['to_send', 'signed_pending']:
                self.ecf_id.unlink()

        res = super(AccountMove, self).button_draft()
        return res

    def button_cancel(self):
        if self.l10n_latam_country_code == "DO" and self.l10n_latam_use_documents:
            if self.ecf_id and self.l10n_do_ecf_send_state in ['delivered_accepted', 'conditionally_accepted', 'delivered_pending']:
                if not self._context.get("cancelled_by_dgii", False):
                    raise UserError("No puede establecer a cancelada una factura enviada y aceptada por DGII.")
            elif self.ecf_id and self.l10n_do_ecf_send_state in ['to_send', 'signed_pending']:
                self.ecf_id.unlink()

        res = super(AccountMove, self).button_cancel()
        return res

    def l10n_do_action_view_document_related(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Document Related'),
            'res_model': 'ecf.document',
            'view_mode': 'tree,form',
            'domain': [('invoice_id', '=', self.id)],
        }

    def action_send_response_acecf(self):
        """Envia la CONFIRMACIÓN DE ACEPTACIÓN O RECHAZO DE LOS DOCUMENTOS ELECTRÓNICOS
        POR PARTE DEL OBLIGADO TRIBUTARIO."""

        company_id = self.company_id
        ecf_config = company_id.ecf_config or company_id.parent_id.ecf_config
        if not ecf_config:
            msg = _("Must be selected an Environment in a Company.")
            _logger.error(msg)
            return False

        if not ecf_config.environment:
            raise UserError("Debe definir un entorno en la Interfaz de la compañia")

        # if not self.xml_amount_total:
        if not self.amount_total:
            msg = _("Must be specific a amount total.")
            _logger.error(msg)
            return False

        if self.l10n_do_company_in_contingency:
            return

        acecf_vals = {
            'name': self.l10n_latam_document_number,
            'invoice_id': self.id,
            'company_id': company_id.id,
            'partner_id': self.partner_id.id,
            'invoice_date': self.invoice_date,
            'state_inv_supplier': self.state_inv_supplier or '1',
            'reject_reason': self.reject_reason,
            'xml_amount_total': self.amount_total,
            'currency_id': self.currency_id.id,
        }

        try:
            acecf_document = self.env["acecf.document"].create(acecf_vals)
            acecf_document.send_ACECF()
        except Exception as e:
            raise ValidationError(e)

        if acecf_document:
            self.write({
                        'l10n_do_acecf_send_state': acecf_document.l10n_do_acecf_send_state,
                        'xml_dgii_acecf_file_name': 'ACECF_%s.xml' % acecf_document.name,
                        'xml_dgii_acecf_file': acecf_document.xml_dgii_acecf_file,
                        'message_detail_dgii_acecf': acecf_document.message_detail_dgii_acecf,
                        'xml_commercial_approval_file': acecf_document.xml_commercial_approval_file,
                        'xml_commercial_approval_file_name': acecf_document.xml_commercial_approval_file_name,
                        })
            return True

        return acecf_document

    # === BUSINESS METHODS ===#

    def _l10n_do_create_doc(self, recreate=False, remove=False):
        if remove:
            self.ecf_id.unlink()

        if not self.ecf_id or recreate:
            if recreate and not remove:
                document_number = self.l10n_do_fiscal_sequence_id.get_fiscal_number()
                self.write({"l10n_latam_document_number": document_number})

            ecf_vals = {}
            ecf_vals.update({
                             'name': self.l10n_latam_document_number,
                             'l10n_latam_document_type_id': self.l10n_latam_document_type_id.id,
                             'invoice_id': self.id,
                             'partner_id': self.partner_id.id,
                             'currency_id': self.currency_id.id,
                             'company_id': self.company_id.id,
                             })

            if self.l10n_do_origin_ncf:
                ecf_vals.update({
                    'l10n_do_origin_ncf': self.l10n_do_origin_ncf,
                })

            if self.l10n_do_ecf_modification_code:
                ecf_vals.update({
                    'l10n_do_ecf_modification_code': self.l10n_do_ecf_modification_code,
                })

            ce_id = self.env['ecf.document'].create(ecf_vals)
            self.write({'ecf_id': ce_id.id})
            return ce_id

    def l10n_do_recreate_document(self):
        if self.ecf_id and self.ecf_id.l10n_do_ecf_send_state == 'delivered_refused':
            """Sustituye factura rechazada por la DGII
               y hace referencia al documento actual rechazado"""

            company_id = self.company_id.id
            ref_doc_vals = {
                'name': 'Sustituye factura rechazada por DGII',
                'ref_number': self.ecf_id.name,
                'ref_date': self.ecf_id.create_date,
                'ref_reason': 'Sustituye factura rechazada por DGII',
                'company_id': company_id,
            }
            write_status = self._l10n_do_create_doc(recreate=True)
            # write_status = self._l10n_do_create_doc(recreate=True, remove=True if not self.sequence_used else False)
            if write_status:
                self.ecf_id.write({'ref_ids': [Command.create(ref_doc_vals)], "is_ref": True})

            return write_status

    def _post(self, soft=True):
        res = super(AccountMove, self)._post(soft)
        # Primero se llama al padre para q genere el consecutivos, establecer la fecha de vencimiento, etc.

        invoices = self._l10n_do_check_moves_for_send()
        for inv in invoices.filtered(lambda x: x.move_type not in ('entry', )
                                               and x.l10n_latam_country_code == "DO"
                                               and x.l10n_latam_use_documents
                                               and x.company_id.l10n_do_ecf_issuer):
            ecf_config = inv.company_id.ecf_config or inv.company_id.parent_id.ecf_config
            if not inv.l10n_do_company_in_contingency:
                netvux_api = NETVUXApi(ecf_config)
                kernel = netvux_api.authentication()
                if not isinstance(kernel, dict):
                    raise ValidationError(kernel)

            ncf_type = inv.get_l10n_do_ncf_type()
            if inv.move_type in ['in_invoice', 'in_refund'] and ncf_type in ["01", "02", "31", "32"]:
                continue

            if inv.move_type in ["in_refund"] and inv.l10n_do_origin_ncf:
                credit_origin_id = self.env["account.move"].sudo().search(
                    [("l10n_latam_document_number", "=", inv.l10n_do_origin_ncf)], limit=1
                )
                if credit_origin_id.l10n_latam_document_type_id.l10n_do_ncf_type not in ["e-minor",
                                                                                         "e-informal",
                                                                                         "e-exterior"]:
                    continue

            if inv.partner_id and inv.l10n_latam_document_type_id:
                if not inv.ecf_id:
                    inv._l10n_do_create_doc()
                elif inv.ecf_id and inv.ecf_id.l10n_do_ecf_send_state == 'delivered_refused':
                    inv.l10n_do_recreate_document()

                valid = inv.ecf_id.action_gen_xml()
                if not inv.l10n_do_company_in_contingency and valid:
                    inv.ecf_id.action_send_to_netvux()

        return res

    def _l10n_do_check_moves_for_send(self):
        """ Ensure the current records are eligible for sent to NETVUX.

                """
        failed_moves = self.filtered(
            lambda o: o.l10n_latam_use_documents and not (o.company_id.ecf_config or o.company_id.parent_id.ecf_config))
        if failed_moves:
            invoices_str = ", ".join(failed_moves.mapped('name'))
            raise UserError(_("Invoices %s not selected an interface in a company.", invoices_str))

        invoices = self
        return invoices

    def l10n_do_invoice_recreate_wizard(self):
        """ Action to open the wizard allowing to recreate a document refused for the selected pos orders.

        :return: An action to open the wizard.
        """
        return {
            'name': _("Recreate Invoices"),
            'type': 'ir.actions.act_window',
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'l10n_do_ecf_invoice.recreate.wizard',
            'target': 'new',
            'context': {'default_move_ids': [Command.set(self.ids)]},
        }

    def _l10n_do_check_invoices_for_recreate(self):
        failed_orders = self.filtered(lambda o: o.ecf_id and o.ecf_id.sequence_used)
        if failed_orders:
            invoices_str = ", ".join(failed_orders.mapped('l10n_latam_document_number'))
            raise UserError(_("Orders %s are not sequence_used.", invoices_str))

        invoices = self
        return invoices

    def l10n_do_action_recreate_document(self):
        records_sorted = self.sorted('id')
        invoices = records_sorted._l10n_do_check_invoices_for_recreate()

        if len(invoices.company_id) != 1:
            raise UserError(_("You can only process orders sharing the same company."))

        for invoice in invoices:
            invoice._l10n_do_create_doc(remove=True)
            invoice.ecf_id.action_gen_xml()

    def get_l10n_do_ncf_type(self):
        """
        Indicates if the document Code Type:

        31: Factura de Crédito Fiscal Electrónica
        32: Factura de Consumo Electrónica
        33: Nota de Débito Electrónica
        34: Nota de Crédito Electrónica
        41: Compras Electrónico
        43: Gastos Menores Electrónico
        44: Regímenes Especiales Electrónica
        45: Gubernamental Electrónico
        46: Comprobante para Exportaciones Electrónico
        47: Comprobante para Pagos al Exterior Electrónico
        """

        self.ensure_one()
        if not self.l10n_latam_document_type_id:
            return False

        return self.l10n_latam_document_type_id.doc_code_prefix[1:]

    def action_annulled_ecf(self):
        self.ensure_one()
        if self.state == 'cancel':
            return

        if not self.ecf_id:
            return

        if self.ecf_id.is_send_netvux:
            raise ValidationError("Solo puede anular ecf que no hayan sido enviados a la DGII.")

        if self.l10n_do_company_in_contingency:
            return

        action = {
            "name": _("Annulled ECF"),
            "type": "ir.actions.act_window",
            "res_model": "ecf.document.to.anecf",
            "target": "new",
            "views": [[self.env.ref('l10n_do_ecf_connector.document_to_acecf_view_form').id, "form"]],
            "context": {
                "default_ncf_from": self.ecf_id.name,
                "default_ncf_to": self.ecf_id.name,
            }
        }
        return action
