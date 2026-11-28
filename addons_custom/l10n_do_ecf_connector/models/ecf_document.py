# -*- coding: utf-8 -*-
from odoo import api, fields, models, _, Command
from odoo.exceptions import UserError, RedirectWarning, ValidationError
from datetime import datetime, timedelta
from . import E31
from . import E32
from . import E33
from . import E34
from . import E41
from . import E43
from . import E44
from . import E45
from . import E46
from . import E47
from odoo.tools import float_compare
from lxml import etree
from ..netvux_api import NETVUXApi, DGII_VERSION
from collections import OrderedDict
import re
import subprocess
import tempfile
import base64
import logging
import requests
import pyqrcode
import json
import xmltodict

_logger = logging.getLogger(__name__)
parser = etree.XMLParser(remove_blank_text=True)

ECF_STATE_MAP = {
    "Aceptado": "delivered_accepted",
    "Aceptado Condicional": "conditionally_accepted",
    "En Proceso": "delivered_pending",
    "Rechazado": "delivered_refused",
    "No encontrado": "not_found",
}


def _get_l10n_do_ecf_send_state(self):
    """Returns actual invoice ECF sending status

    - to_send: default state.
    - invalid: sent ecf didn't pass XSD validation.
    - contingency: DGII unreachable by external service. VentaX should send it later
      until delivered accepted state is received.
    - delivered_accepted: expected state that indicate everything is ok with ecf
      issuing.
    - conditionally_accepted: DGII has accepted the ECF but has some remarks
    - delivered_refused: ecf rejected by DGII.
    - not_sent: VentaX have not connection.
    - service_unreachable: external service may be down.
    - signed_pending: ECF was signed but API could not reach DGII. May be resend
      later.

    """
    return [
        ("to_send", _("To sent")),
        ("signed_pending", _("Signed and pending")),
        ("not_sent", _("Could not send the e-CF")),
        ("contingency", _("Contingency")),
        ("delivered_accepted", _("Delivered and accepted")),
        ("conditionally_accepted", _("Conditionally accepted")),
        ("delivered_pending", _("Delivered and pending")),
        ("delivered_refused", _("Delivered and refused")),
        ("not_found", _("Not Found")),
    ]


class ECFDocument(models.Model):
    _name = 'ecf.document'
    _description = 'Electronic Document'
    _inherit = ["portal.mixin", "mail.thread", "mail.activity.mixin"]
    _order = "create_date desc"

    name = fields.Char(string='e-NCF', readonly=True, required=True)
    invoice_id = fields.Many2one('account.move', string='Invoice', ondelete='restrict', readonly=True,
                                 required=True, index=True)
    l10n_latam_document_type_id = fields.Many2one('l10n_latam.document.type', string='Voucher Type', readonly=True)
    ncf_type = fields.Char(compute="_compute_ncf_type")
    is_rfce = fields.Boolean(compute="_compute_ncf_type", string="Is RFECF")
    l10n_do_ecf_send_state = fields.Selection(selection=_get_l10n_do_ecf_send_state, string="e-CF Send State",
                                              copy=False, required=True, readonly=True, default="to_send",
                                              tracking=True, index=True,
                                              help="No enviado(Estado por defecto): ECF en borrador. En este punto aun no se ha enviado el xml."
                                                   "\n Firmado y pendiente: ECF firmado y pendiente de enviar a la DGII."
                                                   "\n Error al enviar a DGII: VentaX no tine conexion."
                                                   "\n Aceptado: ECF recepcionado y procesado de forma exitosa por la FGII."
                                                   "\n Aceptado Condicional: ECF recepcionado y procesado, no cumplió en algún punto pero que no ameritó el rechazo."
                                                   "\n Pendiente: ECF recepcionado y procesado, corresponde a que el comprobante aún no ha sido validado y por ende se debe esperar un tiempo prudencial antes de volver a consultar."
                                                   "\n Rechazado: ECF recepcionado y procesado, implica la nulidad del comprobante para fines tributario debido a que en algún punto no cumplió."
                                              )
    company_id = fields.Many2one('res.company', string='Company', required=True)
    company_currency_id = fields.Many2one(
        string='Company Currency',
        related='company_id.currency_id', readonly=True,
    )
    partner_id = fields.Many2one('res.partner', string='Partner', readonly=True)
    xml_file = fields.Binary("XML File", attachment=True,
                             help="This field holds the XML file generated and signed by system")
    xml_file_name = fields.Char("Name of XML file")
    xml_netvux_file = fields.Binary("XML NETVUX File", attachment=True,
                                    help="This field holds the XML file generated and signed by system")
    xml_netvux_file_name = fields.Char("Name of XML file")
    currency_id = fields.Many2one('res.currency', readonly=True, string='Currency')
    xml_amount_tax = fields.Monetary('Amount Total Tax')
    xml_amount_total = fields.Monetary('Amount Total')
    xml_amount_untaxed_signed = fields.Monetary('Amount Untaxed Signed', related="invoice_id.amount_untaxed_signed")
    is_send_netvux = fields.Boolean(compute="_compute_is_send_netvux")
    sequence_used = fields.Boolean()
    netvux_warning_message = fields.Html(readonly=True, copy=False, default="")
    acknowledgment_receipt = fields.Selection([('0', 'e-CF Accept'), ('1', 'e-CF Decline')], readonly=True)
    l10n_do_origin_ncf = fields.Char(
        string="Modifies",
        copy=False,
        readonly=True,
    )
    l10n_do_ecf_modification_code = fields.Selection(
        string="e-CF Modification Code",
        selection=lambda self: self.env[
            "account.move"
        ]._get_l10n_do_ecf_modification_code(),
        copy=False,
        readonly=True,
    )

    # Response DGII
    xml_dgii_file = fields.Binary(string="XML DGII File", attachment=True, copy=False)
    xml_dgii_file_name = fields.Char(string="Nombre Archivo XML", copy=False)
    message_detail_dgii = fields.Text(string="Archivo XML Text", copy=False)
    customer_decision = fields.Selection([('pending', 'Pending'),
                                          ('accepted', 'Accepted'),
                                          ('system_accepted', 'System Approved'),
                                          ('reject', 'Reject')],
                                         default='pending')

    # QR
    l10n_do_ecf_security_code = fields.Char(string="e-CF Security Code", copy=False, readonly=True)
    l10n_do_ecf_sign_date = fields.Char(string="e-CF Sign Date", copy=False, readonly=True)
    l10n_do_electronic_stamp = fields.Text(string="Electronic Stamp", copy=False, readonly=True)
    QR_code = fields.Binary(string="Code QR", readonly=True, copy=False)

    # Mail
    state_mail = fields.Selection([('not_sent', 'Not Sent'),
                                   ('sent', 'Sent'),
                                   ('not_mail', 'Not Email')], string="State Email", default='not_sent', copy=False)

    # help to reference the current rejected document
    ref_ids = fields.Many2many('ecf.reference', string='Reference Documents')
    is_ref = fields.Boolean(default=False, help="Indicates whether the document is a substitute for a rejected invoice")

    # === COMPUTE METHODS ===#

    def _compute_is_send_netvux(self):
        for record in self:
            record.is_send_netvux = record.l10n_do_ecf_send_state in ['delivered_accepted', 'conditionally_accepted',
                                                                      'delivered_pending', 'delivered_refused']

    def _compute_ncf_type(self):
        for record in self:
            l10n_do_ncf_type = record.get_l10n_do_ncf_type()
            record.ncf_type = l10n_do_ncf_type
            # record.is_rfce = (record.xml_amount_untaxed_signed and l10n_do_ncf_type == '32') and \
            #                  record.xml_amount_untaxed_signed < 250000.00 or False
            record.is_rfce = l10n_do_ncf_type == '32' and record.xml_amount_untaxed_signed < 250000.00 or False

    # ===== BUTTONS =====

    def action_gen_xml(self):
        self.ensure_one()
        if self.xml_file:
            raise ValidationError(_('Error XML file already generated and cannot be modified'))

        # if len(self.invoice_id.invoice_line_ids) == 0 or abs(self.xml_amount_untaxed_signed) == 0.00:
        #     # Order is amount == 0 and no lines in it,
        #     # let's not create an XML for it
        #     return False
        try:
            cedoc = self._gen_cedoc()
            file = tempfile.NamedTemporaryFile(delete=False)
            file.write(b'<?xml version="1.0" encoding="utf-8"?>')
            cedoc.export(file, 0, namespacedef_="", pretty_print=True)
            file.write(b'\n')
            file.close()

            return self._xml_doc(file.name)
        except Exception as e:
            self.message_post(body="No se pudo generar el XML: \n %s" % e)
            return False

    def action_recreate_xml(self):
        self.xml_file = None
        self.action_gen_xml()
        self.action_send_to_netvux()

    def action_send_to_netvux(self):
        company_id = self.company_id
        ecf_config = company_id.ecf_config or company_id.parent_id.ecf_config
        if not ecf_config:
            action = self.env.ref("base.action_res_company_form")
            msg = _("Must be selected an Environment in a Company.")
            raise RedirectWarning(msg, action.id, _("Go to Setting"))

        if not ecf_config.environment:
            raise UserError("Debe definir un entorno en la Interfaz de la compañia")

        if not self.xml_file:
            self.action_gen_xml()

        return self._send_to_netvux()

    def action_request_state_to_netvux(self):
        company_id = self.company_id
        ecf_config = company_id.ecf_config or company_id.parent_id.ecf_config
        if not ecf_config:
            action = self.env.ref("base.action_res_company_form")
            msg = _("Must be selected an Environment in a Company.")
            raise RedirectWarning(msg, action.id, _("Go to Setting"))

        env = ecf_config.environment

        if not env:
            raise UserError("Debe definir un entorno en la Interfaz de la compañia")

        # if env == 'CerteCF':
        #     raise UserError(_("This service is not available in this environment (%s)") % env)

        return self._action_request_state_to_netvux()

    def action_send_mail(self):
        self.ensure_one()
        self._send_mail()

    def action_send_to_receptor(self):
        self.ensure_one()
        self.cron_arecf_sent_to_api_reception()

    # === BUSINESS METHODS ===#

    def _xml_doc(self, filename):
        if self.xml_file:
            raise ValidationError(_('Error XML file already generated and cannot be modified'))

        ecf_name = self.company_id.vat + "" + self.name
        args = 'mv ' + filename
        args = args.split()
        signed_filename = "/tmp/{}.xml".format(ecf_name)
        args.append(signed_filename)
        subprocess.run(args)
        xml_f = open(signed_filename, 'rb')
        xml_file = xml_f.read()
        xml_encoded = bytes(xml_file)
        subprocess.call(['rm', '-f', signed_filename])
        _logger.info("##### ECF GENERADO: " + signed_filename)
        self.write({"xml_file": base64.b64encode(xml_encoded),
                    "xml_file_name": "{}.xml".format(ecf_name),
                    })

        xml_f.close()
        return True

    def gen_emisor(self, classdoc):
        """Retorna la instancia de un emisor

            :param object classdoc: Clase del tipo de documento.
            """

        if not self.company_id.vat:
            raise ValidationError(_('Your company has not defined an NIF.'))
        if not self.company_id.name:
            raise ValidationError(_('Your company has not defined an Name.'))
        if not self.company_id.street or not len(str(self.company_id.street).strip()):
            action = self.env.ref("base.action_res_company_form")
            msg = _('Your company has not defined a street.')
            raise RedirectWarning(msg, action.id, _("Go to Companies"))

        sender = classdoc.Emisor(RNCEmisor=self.company_id.vat,
                                 RazonSocialEmisor=self.limit(self.company_id.name, 150),
                                 DireccionEmisor=self.limit(self.company_id.street, 100),
                                 FechaEmision=self.invoice_id.invoice_date,
                                 )

        return sender

    def gen_totales(self, classdoc):
        """Invoice amounts related values.

            :param object classdoc: Clase del tipo de documento.
            """
        self.ensure_one()
        self.xml_amount_tax = self.invoice_id.amount_tax
        self.xml_amount_total = self.invoice_id.amount_total
        l10n_do_ncf_type = self.ncf_type
        tax_data = self.get_taxed_amount_data()
        total_taxed = sum(
            [
                tax_data["18_taxed_base"],
                tax_data["16_taxed_base"],
                tax_data["0_taxed_base"],
            ]
        )
        total_itbis = sum(
            [
                tax_data["18_taxed_amount"],
                tax_data["16_taxed_amount"],
                tax_data["0_taxed_amount"],
            ]
        )

        rate = 1
        is_company_currency = self.is_company_currency()
        if not is_company_currency:
            rate = abs(
                round(1 / (self.invoice_id.amount_total / (self.invoice_id.amount_total_signed or 1) or 1), 2)
            )

        if l10n_do_ncf_type not in ("43", "44") and total_taxed:
            totales = classdoc.Totales(
                MontoTotal=abs(round(total_taxed + total_itbis + tax_data['exempt_amount'], 2) * rate))
        else:
            totales = classdoc.Totales(MontoTotal=abs(round(self.invoice_id.amount_untaxed, 2) * rate))

        if l10n_do_ncf_type not in ("43", "44", "47"):
            if total_taxed:
                totales.set_MontoGravadoTotal(abs(round(total_taxed, 2)) * rate)
            if tax_data["18_taxed_base"] and l10n_do_ncf_type != '46':
                totales.set_MontoGravadoI1(abs(round(tax_data["18_taxed_base"], 2)) * rate)
            if tax_data["16_taxed_base"] and l10n_do_ncf_type != '46':
                totales.set_MontoGravadoI2(abs(round(tax_data["16_taxed_base"], 2)) * rate)
            if tax_data["0_taxed_base"]:
                totales.set_MontoGravadoI3(abs(round(tax_data["0_taxed_base"], 2)) * rate)
            if tax_data["exempt_amount"]:
                totales.set_MontoExento(abs(round(tax_data["exempt_amount"], 2)) * rate)
            if tax_data["18_taxed_base"] and l10n_do_ncf_type != '46':
                totales.set_ITBIS1(18)
            if tax_data["16_taxed_base"] and l10n_do_ncf_type != '46':
                totales.set_ITBIS2(16)
            if tax_data["0_taxed_base"]:
                totales.set_ITBIS3(0)
            if tax_data["0_taxed_base"]:
                totales.set_TotalITBIS(0)
            if total_taxed:
                totales.set_TotalITBIS(abs(round(total_itbis, 2)) * rate)
            if tax_data["18_taxed_base"] and l10n_do_ncf_type != '46':
                totales.set_TotalITBIS1(abs(round(tax_data["18_taxed_amount"], 2)) * rate)
            if tax_data["16_taxed_base"] and l10n_do_ncf_type != '46':
                totales.set_TotalITBIS2(abs(round(tax_data["16_taxed_amount"], 2)) * rate)
            if tax_data["0_taxed_base"]:
                totales.set_TotalITBIS3(abs(round(tax_data["0_taxed_amount"], 2)) * rate)
        else:
            if tax_data["exempt_amount"]:
                totales.set_MontoExento(abs(round(tax_data["exempt_amount"], 2)) * rate)

        if l10n_do_ncf_type not in ("43", "44", "45"):
            if tax_data["itbis_withholding_amount"] or l10n_do_ncf_type == "41":
                totales.set_TotalITBISRetenido(abs(
                    round(tax_data["itbis_withholding_amount"], 2)
                ) * rate)
            if tax_data["isr_withholding_amount"] or l10n_do_ncf_type in ("41", "47"):
                totales.set_TotalISRRetencion(abs(
                    round(tax_data["isr_withholding_amount"], 2)
                ) * rate)

        return totales

    def _get_taxed_tips_data(self, detalles_items):
        group_data = {"001": {'TipoImpuesto': "001",
                              "TasaImpuestoAdicional": 10.0,
                              "OtrosImpuestosAdicionales": 0.00,
                              }}

        for it in detalles_items.get_Item():
            if it.get_TablaImpuestoAdicional():
                imp_ad = it.get_TablaImpuestoAdicional()
                for aa in imp_ad.get_ImpuestoAdicional():
                    tax_tips_id = self.env["account.tax"].search([('ecf_code', '=', aa.get_TipoImpuesto()),
                                                                  ('company_id', 'parent_of', self.company_id.ids),
                                                                  ('country_id', '=', self.env.ref("base.do").id)
                                                                  ], limit=1)
                    value_tax = (it.get_MontoItem() * tax_tips_id.amount) / 100
                    row = group_data[aa.get_TipoImpuesto()]
                    row['OtrosImpuestosAdicionales'] += value_tax

        return group_data

    def _gen_otra_mondeda(self, encabezado, classdoc):
        """Only used if invoice currency is not company currency

            :param object encabezado: Instancia del Encabezado del Elemento raiz.
            :param object classdoc: Clase del tipo de documento.
            """

        l10n_do_ncf_type = self.ncf_type
        otra_mondeda = classdoc.OtraMoneda()
        otra_mondeda.set_TipoMoneda(self.currency_id.name)
        otra_mondeda.set_TipoCambio(abs(
            round(1 / (self.invoice_id.amount_total / (self.invoice_id.amount_total_signed or 1) or 1), 2)
        ))
        rate = otra_mondeda.get_TipoCambio()

        if l10n_do_ncf_type not in ("43", "44", "46", "47"):
            if encabezado.get_Totales().get_MontoGravadoTotal():
                otra_mondeda.set_MontoGravadoTotalOtraMoneda(round(
                    encabezado.get_Totales().get_MontoGravadoTotal()
                    / rate,
                    2,
                ))
            if encabezado.get_Totales().get_MontoGravadoI1():
                otra_mondeda.set_MontoGravado1OtraMoneda(round(
                    encabezado.get_Totales().get_MontoGravadoI1()
                    / rate,
                    2,
                ))
            if encabezado.get_Totales().get_MontoGravadoI2():
                otra_mondeda.set_MontoGravado2OtraMoneda(round(
                    encabezado.get_Totales().get_MontoGravadoI2()
                    / rate,
                    2,
                ))
            if encabezado.get_Totales().get_MontoGravadoI3():
                otra_mondeda.set_MontoGravado3OtraMoneda(round(
                    encabezado.get_Totales().get_MontoGravadoI3()
                    / rate,
                    2,
                ))

        if l10n_do_ncf_type not in ("46",) and encabezado.get_Totales().get_MontoExento():
            otra_mondeda.set_MontoExentoOtraMoneda(round(
                encabezado.get_Totales().get_MontoExento()
                / rate,
                2,
            ))

        if l10n_do_ncf_type not in ("43", "44", "47") and encabezado.get_Totales().get_MontoGravadoTotal():
            otra_mondeda.set_TotalITBISOtraMoneda(round(
                encabezado.get_Totales().get_TotalITBIS()
                / rate,
                2,
            ))

        if l10n_do_ncf_type not in ("43", "44", "46", '47') and encabezado.get_Totales().get_MontoGravadoI1():
            otra_mondeda.set_TotalITBIS1OtraMoneda(round(
                encabezado.get_Totales().get_TotalITBIS1()
                / rate,
                2,
            ))

        if l10n_do_ncf_type not in ("43", "44", "46", "47") and encabezado.get_Totales().get_MontoGravadoI2():
            otra_mondeda.set_TotalITBIS2OtraMoneda(round(
                encabezado.get_Totales().get_TotalITBIS2()
                / rate,
                2,
            ))
        if l10n_do_ncf_type not in ("43", "44", "47") and encabezado.get_Totales().get_MontoGravadoI3():
            otra_mondeda.set_TotalITBIS3OtraMoneda(round(
                encabezado.get_Totales().get_TotalITBIS3()
                / rate,
                2,
            ))

        monto_total_otra_moneda = 0
        if l10n_do_ncf_type not in ("43", "44", "47"):
            monto_total_otra_moneda += otra_mondeda.get_TotalITBISOtraMoneda()

        if l10n_do_ncf_type not in ("43", "44", "47"):
            monto_total_otra_moneda += otra_mondeda.get_MontoGravadoTotalOtraMoneda()

        if l10n_do_ncf_type not in ("46", ):
            monto_total_otra_moneda += otra_mondeda.get_MontoExentoOtraMoneda()

        if l10n_do_ncf_type not in ("43", "44", "46", "47"):
            monto_total_otra_moneda += otra_mondeda.get_TotalITBIS3OtraMoneda()

        otra_mondeda.set_MontoTotalOtraMoneda(monto_total_otra_moneda)
        return otra_mondeda

    def _get_item_withholding_vals(self, invoice_line):
        """ Returns invoice line withholding taxes values """

        line_withholding_vals = invoice_line.tax_ids.compute_all(
            price_unit=invoice_line.price_unit,
            currency=invoice_line.currency_id,
            quantity=invoice_line.quantity,
            product=invoice_line.product_id,
            partner=invoice_line.move_id.partner_id,
            is_refund=True if invoice_line.move_id.move_type == "in_refund" else False,
        )

        withholding_vals = OrderedDict()
        itbis_group = self.env["account.tax.group"].search(
            [('name', '=', 'ITBIS'),
             ('company_id', 'parent_of', self.company_id.ids),
             ('country_id', '=', self.env.ref("base.do").id)], limit=1)
        isr_group = self.env["account.tax.group"].search(
            [('name', '=', 'ISR'),
             ('company_id', 'parent_of', self.company_id.ids),
             ('country_id', '=', self.env.ref("base.do").id)], limit=1)

        itbis_withhold_amount = abs(
            sum(
                tax["amount"]
                for tax in line_withholding_vals["taxes"]
                if tax["amount"] < 0
                and self.env["account.tax"].browse(tax["id"]).tax_group_id == itbis_group
            )
        )
        isr_withhold_amount = abs(
            sum(
                tax["amount"]
                for tax in line_withholding_vals["taxes"]
                if tax["amount"] < 0
                and self.env["account.tax"].browse(tax["id"]).tax_group_id == isr_group
            )
        )

        if itbis_withhold_amount or self.ncf_type == "41":
            withholding_vals["MontoITBISRetenido"] = itbis_withhold_amount

        withholding_vals["MontoISRRetenido"] = isr_withhold_amount
        return withholding_vals

    def _gen_invoice(self, cedoc, classdoc):
        """Product lines related values

            :param object cedoc: Instancia u objeto del Elemento raiz.
            :param object classdoc: Clase del tipo de documento.

            :returns: tuple (response, vals)
            """

        detalle = classdoc.DetallesItems()
        is_company_currency = self.is_company_currency()
        itbis_group = self.env["account.tax.group"].search(
            [('name', '=', 'ITBIS'),
             ('company_id', 'parent_of', self.company_id.ids),
             ('country_id', '=', self.env.ref("base.do").id)], limit=1)

        tips_group = self.env["account.tax.group"].search(
            [('name', '=', 'Propina'),
             ('company_id', 'parent_of', self.company_id.ids),
             ('country_id', '=', self.env.ref("base.do").id)], limit=1)

        l10n_do_ncf_type = self.ncf_type

        def get_invoicing_indicator(inv_line):
            "IndicadorFacturacion"
            if l10n_do_ncf_type in ('43', '44', '47'):
                return 4

            if not inv_line.tax_ids:
                return 4
            tax_set = set(
                tax.amount
                for tax in inv_line.tax_ids
                if tax.tax_group_id.id == itbis_group.id
            )
            if len(tax_set) > 1 or 18 in tax_set:
                return 1
            elif 16 in tax_set:
                return 2
            elif l10n_do_ncf_type == "46" and 0 in tax_set:
                return 3
            else:
                return 4

        # Lineas en positivo.
        for i, line in enumerate(
                self.invoice_id.invoice_line_ids.filtered(lambda l: l.display_type == 'product' and
                                                                    l.quantity and l.price_unit >= 0).sorted(
                    "sequence"
                ),
                1,
        ):
            total_discount = 0.00
            rate = 1
            if cedoc.get_Encabezado().get_OtraMoneda():
                rate = cedoc.get_Encabezado().get_OtraMoneda().get_TipoCambio()

            product_id = line.product_id
            product_name = product_id.name if product_id else (line.name or "S/N")

            item = classdoc.Item(
                NumeroLinea=i,
                NombreItem=self.limit(product_name or 'S/N', 80),
                IndicadorBienoServicio=2 if (product_id and product_id.type == "service") or l10n_do_ncf_type == "47"
                else 1,
                CantidadItem=abs(line.quantity),
                PrecioUnitarioItem=abs(
                    round(
                        line.price_unit if is_company_currency else line.price_unit * rate,
                        4,
                    )
                ),
                MontoItem=abs((line.quantity * line.price_unit) * rate),
                IndicadorFacturacion=get_invoicing_indicator(line),
            )

            if product_id and product_id.default_code:
                tabla_codigo_item = classdoc.TablaCodigosItem()
                codigo_item = classdoc.CodigosItem(TipoCodigo="INTERNA",
                                                   CodigoItem=self.limit(product_id.default_code, 35))
                tabla_codigo_item.add_CodigosItem(codigo_item)
                item.set_TablaCodigosItem(tabla_codigo_item)

            if l10n_do_ncf_type in ("41", "47"):  # Tag Retencion es obligatorio en E41 y E47.
                withholding_vals = OrderedDict([("IndicadorAgenteRetencionoPercepcion", 1)])
                for k, v in self._get_item_withholding_vals(line).items():
                    withholding_vals[k] = round(
                        v if is_company_currency else v * rate, 2
                    )
                retencion = classdoc.Retencion(IndicadorAgenteRetencionoPercepcion=1)

                for val in withholding_vals:
                    if val == 'MontoITBISRetenido':
                        retencion.set_MontoITBISRetenido(withholding_vals[val])
                    if val == 'MontoISRRetenido':
                        retencion.set_MontoISRRetenido(withholding_vals[val])

                item.set_Retencion(retencion)

            if line.discount and l10n_do_ncf_type not in ("41", "43", "44", "46", "47"):
                price_wo_discount = line.quantity * line.price_unit
                price_with_discount = price_wo_discount * (1 - (line.discount / 100.0))

                discount_amount = (
                    abs(round(price_with_discount - price_wo_discount, 2))
                    if line.discount
                    else 0
                )

                discount_amount = (
                    discount_amount
                    if is_company_currency
                    else round(discount_amount * rate, 2)
                )

                total_discount += discount_amount
                item.set_DescuentoMonto(discount_amount)
                tabla_sub_descuento = classdoc.TablaSubDescuento()

                sub_descuento = classdoc.SubDescuento(TipoSubDescuento="%",
                                                      SubDescuentoPorcentaje=line.discount,
                                                      MontoSubDescuento=discount_amount)

                tabla_sub_descuento.add_SubDescuento(sub_descuento)
                item.set_TablaSubDescuento(tabla_sub_descuento)

            if total_discount:
                item.set_MontoItem(item.get_MontoItem() - total_discount)

            if line.name:
                item.set_DescripcionItem(self.limit(line.name, 100))

            if line.product_uom_id:
                if not line.product_uom_id.ecf_code:
                    raise ValidationError('La unidad de medida no tiene codigo para la DGII.')
                item.set_UnidadMedida(line.product_uom_id.ecf_code)
            else:
                item.set_UnidadMedida('43')

            taxes = line.tax_ids
            if not taxes:
                logging.warning("Existen lineas sin impuestos y esto puede ser motivo de Aceptado Condicional por la DGII.")

            # Tax Tip
            taxes = line.tax_ids.filtered(lambda imp: imp.tax_group_id.id == tips_group.id)
            if taxes:
                tabla_imp_ad = classdoc.ImpuestosAdicionales()

                for t in taxes:
                    imp1 = classdoc.ImpuestoAdicional(TipoImpuesto=t.ecf_code)
                    tabla_imp_ad.add_ImpuestoAdicional(imp1)

                item.set_TablaImpuestoAdicional(tabla_imp_ad)

            detalle.add_Item(item)

        # Lineas en negativo (descuentos).
        if l10n_do_ncf_type not in ('43', '47'):
            descuentos_recargos = classdoc.DescuentosORecargos()
            for i, line in enumerate(
                    self.invoice_id.invoice_line_ids.filtered(
                        lambda l: l.display_type == 'product' and l.quantity and l.price_unit < 0).sorted(
                        "sequence"
                    ),
                    1,
            ):
                descuento_item = classdoc.DescuentoORecargo(NumeroLinea=i,
                                                            TipoAjuste="D",
                                                            DescripcionDescuentooRecargo=self.limit(line.name or 'S/N', 45),
                                                            TipoValor="$",
                                                            MontoDescuentooRecargo=abs(line.quantity * line.price_unit),
                                                            IndicadorFacturacionDescuentooRecargo=get_invoicing_indicator(line))
                descuentos_recargos.add_DescuentoItem(descuento_item)

            if descuentos_recargos.get_DescuentoItem():
                cedoc.set_DescuentosORecargos(descuentos_recargos)

        cedoc.set_DetallesItems(detalle)
        return cedoc

    def _gen_informacion_referencia(self, cedoc, classdoc, origin_id):
        """Informacion Referencia

            :param object cedoc: Instancia del Elemento raiz.
            :param object classdoc: Clase del tipo de documento.
            :param object origin_id: Origen.

            :returns: tuple (response, vals)
            """

        info_referencia = classdoc.InformacionReferencia(NCFModificado=self.invoice_id.l10n_do_origin_ncf,
                                                         FechaNCFModificado=origin_id.invoice_date,
                                                         CodigoModificacion=int(
                                                             self.invoice_id.l10n_do_ecf_modification_code or "1"),
                                                         )
        if self.invoice_id.ref:
            info_referencia.set_RazonModificacion(self.invoice_id.ref)

        if self.invoice_id.l10n_do_ecf_modification_code == "2":  # TODO: Estudiar bien los CodigoModificacion (2,3,4,5).
            "Para el codigo de modificacion: 2 el comprobante debe tener un monto total igual cero."

            totales = cedoc.get_Encabezado().get_Totales()
            totales.set_MontoTotal(0.00)

        cedoc.set_InformacionReferencia(info_referencia)

    def gen_encabezado(self):
        """Logica y validaciones del encabezado de tipo de documento.

            :returns: obj del encabezado del tipo de documento electronico.
            """

        l10n_do_ncf_type = self.ncf_type
        version = DGII_VERSION
        invoice_id = self.invoice_id
        itbis_group = self.env["account.tax.group"].search(
            [('name', '=', 'ITBIS'), ('country_id', '=', self.env.ref("base.do").id)], limit=1)
        indicador_monto_gravado = int(
            any(
                True
                for t in invoice_id.invoice_line_ids.tax_ids.filtered(
                    lambda tax: tax.tax_group_id.id == itbis_group.id
                )
                if t.price_include
            )
        )

        if l10n_do_ncf_type == "31":
            """Factura de Credito Fiscal Electronica"""
            if not self.name:
                raise ValidationError('No esta definida la secuencia para este tipo de documento.')

            if not invoice_id.l10n_do_ncf_expiration_date:
                raise ValidationError(
                    'No esta definida la fecha de vencimiento de la secuencia para este tipo de comprobante.')

            classdoc = E31
            IdDoc = classdoc.IdDoc(TipoeCF=l10n_do_ncf_type,
                                   eNCF=self.name,
                                   FechaVencimientoSecuencia=invoice_id.l10n_do_ncf_expiration_date,
                                   TipoIngresos=invoice_id.l10n_do_income_type,
                                   TipoPago=self.get_payment_type(),
                                   )

            IdDoc.set_IndicadorMontoGravado(indicador_monto_gravado)

            if IdDoc.get_TipoPago() == 2:  # Pago a credito
                IdDoc.set_FechaLimitePago(invoice_id.invoice_date_due)
            if invoice_id.invoice_payment_term_id:
                delta = invoice_id.invoice_date_due - invoice_id.invoice_date
                IdDoc.set_TerminoPago(self.limit("%s días" % delta.days, 15))

            sender = self.gen_emisor(classdoc)
            buyer = self.gen_comprador(classdoc)
            encabezado = classdoc.Encabezado(Version=version,
                                             IdDoc=IdDoc,
                                             Emisor=sender,
                                             Comprador=buyer,
                                             Totales=None,
                                             )

            return encabezado
        elif l10n_do_ncf_type == '32':
            """Factura de Consumo Electronica"""
            if not self.name:
                raise ValidationError('No esta definida la secuencia para este tipo de documento.')

            classdoc = E32
            IdDoc = classdoc.IdDoc(TipoeCF=l10n_do_ncf_type,
                                   eNCF=self.name,
                                   TipoIngresos=invoice_id.l10n_do_income_type,
                                   TipoPago=self.get_payment_type(),
                                   )
            IdDoc.set_IndicadorMontoGravado(indicador_monto_gravado)

            if IdDoc.get_TipoPago() == 2:  # Pago a credito
                IdDoc.set_FechaLimitePago(invoice_id.invoice_date_due)
            if invoice_id.invoice_payment_term_id:
                delta = invoice_id.invoice_date_due - invoice_id.invoice_date
                IdDoc.set_TerminoPago(self.limit("%s días" % delta.days, 15))

            sender = self.gen_emisor(classdoc)
            buyer = self.gen_comprador(classdoc)
            encabezado = classdoc.Encabezado(Version=version,
                                             IdDoc=IdDoc,
                                             Emisor=sender,
                                             Comprador=buyer,
                                             Totales=None,
                                             )

            return encabezado
        elif l10n_do_ncf_type == '33':
            """Nota de Débito Electrónica"""
            if not self.name:
                raise ValidationError('No esta definida la secuencia para este tipo de documento.')

            if not invoice_id.l10n_do_ncf_expiration_date:
                raise ValidationError(
                    'No esta definida la fecha de vencimiento de la secuencia para este tipo de comprobante.')

            classdoc = E33
            IdDoc = classdoc.IdDoc(TipoeCF=l10n_do_ncf_type,
                                   eNCF=self.name,
                                   FechaVencimientoSecuencia=invoice_id.l10n_do_ncf_expiration_date,
                                   TipoIngresos=invoice_id.l10n_do_income_type,
                                   TipoPago=self.get_payment_type(),
                                   )

            IdDoc.set_IndicadorMontoGravado(indicador_monto_gravado)

            if IdDoc.get_TipoPago() == 2:  # Pago a credito
                IdDoc.set_FechaLimitePago(invoice_id.invoice_date_due)
            if invoice_id.invoice_payment_term_id:
                delta = invoice_id.invoice_date_due - invoice_id.invoice_date
                IdDoc.set_TerminoPago(self.limit("%s días" % delta.days, 15))

            sender = self.gen_emisor(classdoc)
            buyer = self.gen_comprador(classdoc)
            encabezado = classdoc.Encabezado(Version=version,
                                             IdDoc=IdDoc,
                                             Emisor=sender,
                                             Comprador=buyer,
                                             Totales=None,
                                             )

            return encabezado
        elif l10n_do_ncf_type == '34':
            """Nota de Crédito Electrónica"""
            if not self.name:
                raise ValidationError('No esta definida la secuencia para este tipo de documento.')

            classdoc = E34
            credit_origin_id = self.env["account.move"].sudo().search(
                [("l10n_latam_document_number", "=", invoice_id.l10n_do_origin_ncf)], limit=1
            )

            if credit_origin_id and float_compare(abs(invoice_id.amount_total_signed), abs(credit_origin_id.amount_total_signed), 2) == 1:
                raise UserError("El monto total deberá ser menor o igual al monto total del e-CF modificado.")

            delta = abs(invoice_id.invoice_date - credit_origin_id.invoice_date)
            IdDoc = classdoc.IdDoc(TipoeCF=l10n_do_ncf_type,
                                   eNCF=self.name,
                                   TipoIngresos=invoice_id.l10n_do_income_type,
                                   TipoPago=self.get_payment_type(),
                                   IndicadorNotaCredito=int(delta.days > 30),
                                   )

            IdDoc.set_IndicadorMontoGravado(indicador_monto_gravado)

            if self.company_id.l10n_do_ecf_deferred_submissions:
                IdDoc.set_IndicadorEnvioDiferido(1)
            if invoice_id.invoice_date_due:
                IdDoc.set_FechaLimitePago(invoice_id.invoice_date_due)

            sender = self.gen_emisor(classdoc)
            buyer = self.gen_comprador(classdoc)
            encabezado = classdoc.Encabezado(Version=version,
                                             IdDoc=IdDoc,
                                             Emisor=sender,
                                             Comprador=buyer,
                                             Totales=None,
                                             )

            return encabezado
        elif l10n_do_ncf_type == '41':
            """Compras Electrónico"""
            if not self.name:
                raise ValidationError('No esta definida la secuencia para este tipo de documento.')

            if (not invoice_id.l10n_do_ncf_expiration_date and invoice_id.l10n_do_fiscal_sequence_id
                    and invoice_id.l10n_do_fiscal_sequence_id.expiration_date):
                l10n_do_ncf_expiration_date = invoice_id.l10n_do_fiscal_sequence_id.expiration_date
            else:
                l10n_do_ncf_expiration_date = invoice_id.l10n_do_ncf_expiration_date

            if not l10n_do_ncf_expiration_date:
                raise ValidationError(
                    'No esta definida la fecha de vencimiento de la secuencia para este tipo de comprobante.')

            if not l10n_do_ncf_expiration_date:
                raise ValidationError(
                    'No esta definida la fecha de vencimiento de la secuencia para este tipo de comprobante.')

            classdoc = E41
            IdDoc = classdoc.IdDoc(TipoeCF=l10n_do_ncf_type,
                                   eNCF=self.name,
                                   FechaVencimientoSecuencia=l10n_do_ncf_expiration_date,
                                   TipoPago=self.get_payment_type(),
                                   )

            IdDoc.set_IndicadorMontoGravado(indicador_monto_gravado)

            if IdDoc.get_TipoPago() == 2:  # Pago a credito
                IdDoc.set_FechaLimitePago(invoice_id.invoice_date_due)
            if invoice_id.invoice_payment_term_id:
                delta = invoice_id.invoice_date_due - invoice_id.invoice_date
                IdDoc.set_TerminoPago(self.limit("%s días" % delta.days, 15))

            sender = self.gen_emisor(classdoc)
            buyer = self.gen_comprador(classdoc)
            encabezado = classdoc.Encabezado(Version=version,
                                             IdDoc=IdDoc,
                                             Emisor=sender,
                                             Comprador=buyer,
                                             Totales=None,
                                             )

            return encabezado
        elif l10n_do_ncf_type == '43':
            """Gastos Menores Electrónico"""
            if not self.name:
                raise ValidationError('No esta definida la secuencia para este tipo de documento.')

            if (not invoice_id.l10n_do_ncf_expiration_date and invoice_id.l10n_do_fiscal_sequence_id
                    and invoice_id.l10n_do_fiscal_sequence_id.expiration_date):
                l10n_do_ncf_expiration_date = invoice_id.l10n_do_fiscal_sequence_id.expiration_date
            else:
                l10n_do_ncf_expiration_date = invoice_id.l10n_do_ncf_expiration_date

            if not l10n_do_ncf_expiration_date:
                raise ValidationError(
                    'No esta definida la fecha de vencimiento de la secuencia para este tipo de comprobante.')

            classdoc = E43
            IdDoc = classdoc.IdDoc(TipoeCF=l10n_do_ncf_type,
                                   eNCF=self.name,
                                   FechaVencimientoSecuencia=l10n_do_ncf_expiration_date,
                                   )

            sender = self.gen_emisor(classdoc)
            encabezado = classdoc.Encabezado(Version=version,
                                             IdDoc=IdDoc,
                                             Emisor=sender,
                                             Totales=None,
                                             )

            return encabezado
        elif l10n_do_ncf_type == '44':
            """Regímenes Especiales Electrónico"""
            if not self.name:
                raise ValidationError('No esta definida la secuencia para este tipo de documento.')

            if (not invoice_id.l10n_do_ncf_expiration_date and invoice_id.l10n_do_fiscal_sequence_id
                    and invoice_id.l10n_do_fiscal_sequence_id.expiration_date):
                l10n_do_ncf_expiration_date = invoice_id.l10n_do_fiscal_sequence_id.expiration_date
            else:
                l10n_do_ncf_expiration_date = invoice_id.l10n_do_ncf_expiration_date

            if not l10n_do_ncf_expiration_date:
                raise ValidationError(
                    'No esta definida la fecha de vencimiento de la secuencia para este tipo de comprobante.')

            classdoc = E44
            IdDoc = classdoc.IdDoc(TipoeCF=l10n_do_ncf_type,
                                   eNCF=self.name,
                                   FechaVencimientoSecuencia=l10n_do_ncf_expiration_date,
                                   TipoIngresos=invoice_id.l10n_do_income_type,
                                   TipoPago=self.get_payment_type(),
                                   )

            if IdDoc.get_TipoPago() == 2:  # Pago a credito
                IdDoc.set_FechaLimitePago(invoice_id.invoice_date_due)
            if invoice_id.invoice_payment_term_id:
                delta = invoice_id.invoice_date_due - invoice_id.invoice_date
                IdDoc.set_TerminoPago(self.limit("%s días" % delta.days, 15))

            sender = self.gen_emisor(classdoc)
            buyer = self.gen_comprador(classdoc)
            encabezado = classdoc.Encabezado(Version=version,
                                             IdDoc=IdDoc,
                                             Emisor=sender,
                                             Comprador=buyer,
                                             Totales=None,
                                             )

            return encabezado
        elif l10n_do_ncf_type == '45':
            """Gubernamental Electrónico"""
            if not self.name:
                raise ValidationError('No esta definida la secuencia para este tipo de documento.')

            if (not invoice_id.l10n_do_ncf_expiration_date and invoice_id.l10n_do_fiscal_sequence_id
                    and invoice_id.l10n_do_fiscal_sequence_id.expiration_date):
                l10n_do_ncf_expiration_date = invoice_id.l10n_do_fiscal_sequence_id.expiration_date
            else:
                l10n_do_ncf_expiration_date = invoice_id.l10n_do_ncf_expiration_date

            if not l10n_do_ncf_expiration_date:
                raise ValidationError(
                    'No esta definida la fecha de vencimiento de la secuencia para este tipo de comprobante.')

            classdoc = E45
            IdDoc = classdoc.IdDoc(TipoeCF=l10n_do_ncf_type,
                                   eNCF=self.name,
                                   FechaVencimientoSecuencia=l10n_do_ncf_expiration_date,
                                   TipoIngresos=invoice_id.l10n_do_income_type,
                                   TipoPago=self.get_payment_type(),
                                   )

            IdDoc.set_IndicadorMontoGravado(indicador_monto_gravado)

            if IdDoc.get_TipoPago() == 2:  # Pago a credito
                IdDoc.set_FechaLimitePago(invoice_id.invoice_date_due)
            if invoice_id.invoice_payment_term_id:
                delta = invoice_id.invoice_date_due - invoice_id.invoice_date
                IdDoc.set_TerminoPago(self.limit("%s días" % delta.days, 15))

            sender = self.gen_emisor(classdoc)
            buyer = self.gen_comprador(classdoc)
            encabezado = classdoc.Encabezado(Version=version,
                                             IdDoc=IdDoc,
                                             Emisor=sender,
                                             Comprador=buyer,
                                             Totales=None,
                                             )

            return encabezado
        elif l10n_do_ncf_type == '46':
            """Comprobante de Exportaciones Electrónico"""
            if not self.name:
                raise ValidationError('No esta definida la secuencia para este tipo de documento.')

            if (not invoice_id.l10n_do_ncf_expiration_date and invoice_id.l10n_do_fiscal_sequence_id
                    and invoice_id.l10n_do_fiscal_sequence_id.expiration_date):
                l10n_do_ncf_expiration_date = invoice_id.l10n_do_fiscal_sequence_id.expiration_date
            else:
                l10n_do_ncf_expiration_date = invoice_id.l10n_do_ncf_expiration_date

            if not l10n_do_ncf_expiration_date:
                raise ValidationError(
                    'No esta definida la fecha de vencimiento de la secuencia para este tipo de comprobante.')

            classdoc = E46
            IdDoc = classdoc.IdDoc(TipoeCF=l10n_do_ncf_type,
                                   eNCF=self.name,
                                   FechaVencimientoSecuencia=l10n_do_ncf_expiration_date,
                                   TipoIngresos=invoice_id.l10n_do_income_type,
                                   TipoPago=self.get_payment_type(),
                                   )

            if IdDoc.get_TipoPago() == 2:  # Pago a credito
                IdDoc.set_FechaLimitePago(invoice_id.invoice_date_due)
            if invoice_id.invoice_payment_term_id:
                delta = invoice_id.invoice_date_due - invoice_id.invoice_date
                IdDoc.set_TerminoPago(self.limit("%s días" % delta.days, 15))

            sender = self.gen_emisor(classdoc)
            buyer = self.gen_comprador(classdoc)
            encabezado = classdoc.Encabezado(Version=version,
                                             IdDoc=IdDoc,
                                             Emisor=sender,
                                             Comprador=buyer,
                                             Totales=None,
                                             )

            return encabezado
        elif l10n_do_ncf_type == '47':
            """Comprobante para Pagos al Exterior Electrónico"""
            if not self.name:
                raise ValidationError('No esta definida la secuencia para este tipo de documento.')

            if (not invoice_id.l10n_do_ncf_expiration_date and invoice_id.l10n_do_fiscal_sequence_id
                    and invoice_id.l10n_do_fiscal_sequence_id.expiration_date):
                l10n_do_ncf_expiration_date = invoice_id.l10n_do_fiscal_sequence_id.expiration_date
            else:
                l10n_do_ncf_expiration_date = invoice_id.l10n_do_ncf_expiration_date

            if not l10n_do_ncf_expiration_date:
                raise ValidationError(
                    'No esta definida la fecha de vencimiento de la secuencia para este tipo de comprobante.')

            classdoc = E47
            IdDoc = classdoc.IdDoc(TipoeCF=l10n_do_ncf_type,
                                   eNCF=self.name,
                                   FechaVencimientoSecuencia=l10n_do_ncf_expiration_date,
                                   )

            if IdDoc.get_TipoPago() == 2:  # Pago a credito
                IdDoc.set_FechaLimitePago(invoice_id.invoice_date_due)
            if invoice_id.invoice_payment_term_id:
                delta = invoice_id.invoice_date_due - invoice_id.invoice_date
                IdDoc.set_TerminoPago(self.limit("%s días" % delta.days, 15))

            sender = self.gen_emisor(classdoc)
            buyer = self.gen_comprador(classdoc)
            encabezado = classdoc.Encabezado(Version=version,
                                             IdDoc=IdDoc,
                                             Emisor=sender,
                                             Comprador=buyer,
                                             Totales=None,
                                             )
            return encabezado

    def gen_comprador(self, classdoc):
        """Logica y validaciones del comprador de tipo de documento.

            :param object classdoc: Clase del tipo de documento.
            :returns: obj del comprador del tipo de documento electronico.
            """

        if not self.partner_id:
            return None

        def validate_and_dpa():
            if self.partner_id.country_id == self.env.ref("base.do"):
                if self.partner_id.state_id:
                    if not self.partner_id.state_id.ecf_code:
                        raise ValidationError('La Provincia seleccionada no tiene codigo para DGII, favor corregir!')
                if self.partner_id.res_municipality_id:
                    if not self.partner_id.res_municipality_id.ecf_code:
                        raise ValidationError('El municipio seleccionada no tiene codigo para DGII, favor corregir!')

        l10n_do_ncf_type = self.ncf_type
        if l10n_do_ncf_type == "31":
            """Credito Fiscal Electronica"""
            if not self.partner_id.vat:
                raise ValidationError(_('The partner has not defined an NIF'))

            validate_and_dpa()
            buyer = classdoc.Comprador(RNCComprador=self.partner_id.vat,
                                       RazonSocialComprador=self.limit(self.partner_id.name, 150),
                                       )

            if self.partner_id.email:
                email = self.partner_id.email.lower()
                email = email.strip()
                if re.match("[^@]+@[^@]+\\.[^@]+", email):
                    buyer.set_CorreoComprador(self.limit(email, 80))
            if self.partner_id.street:
                buyer.set_DireccionComprador(self.limit(self.partner_id.street, 100))
            if self.partner_id.res_municipality_id:
                buyer.set_MunicipioComprador(self.partner_id.res_municipality_id.ecf_code)
            if self.partner_id.state_id:
                buyer.set_ProvinciaComprador(self.partner_id.state_id.ecf_code)

            return buyer
        elif l10n_do_ncf_type == '32':
            """Consumo Electronica"""
            partner_vat = self.partner_id.vat or ""
            amount_total_signed = self.xml_amount_untaxed_signed
            if amount_total_signed >= 250000:
                if not partner_vat:
                    raise ValidationError(_('For amount >= 2500 must be specific a RNC'))
                if not self.partner_id.name:
                    raise ValidationError(_('For amount >= 2500 must be specific a Razon Social o Name'))

            validate_and_dpa()
            buyer = classdoc.Comprador(RazonSocialComprador=self.limit(self.partner_id.name, 80))

            if self.is_l10n_do_partner() and self.partner_id.vat:
                buyer.set_RNCComprador(partner_vat)
            elif not self.is_l10n_do_partner() and self.partner_id.vat and self.xml_amount_untaxed_signed >= 250000:
                buyer.set_IdentificadorExtranjero(partner_vat)

            if self.partner_id.phone:
                buyer.set_ContactoComprador(self.limit(self.partner_id.phone, 80))
            if self.partner_id.email:
                email = self.partner_id.email.lower()
                email = email.strip()
                if re.match("[^@]+@[^@]+\\.[^@]+", email):
                    buyer.set_CorreoComprador(self.limit(email, 80))
            if self.partner_id.street:
                buyer.set_DireccionComprador(self.limit(self.partner_id.street, 100))
            if self.partner_id.res_municipality_id:
                buyer.set_MunicipioComprador(self.partner_id.res_municipality_id.ecf_code)
            if self.partner_id.state_id:
                buyer.set_ProvinciaComprador(self.partner_id.state_id.ecf_code)

            return buyer
        elif l10n_do_ncf_type == '33':
            """Nota de Débito Electrónica"""
            partner_vat = self.partner_id.vat or ""
            amount_total_signed = self.invoice_id.amount_total_signed
            if float_compare(amount_total_signed, float(250000.00), 2) == 1:
                if not partner_vat:
                    raise ValidationError(_('For amount >= 2500 must be specific a RNC'))
                if not self.partner_id.name:
                    raise ValidationError(_('For amount >= 2500 must be specific a Razon Social o Name'))

            buyer = classdoc.Comprador(RazonSocialComprador=self.limit(self.partner_id.name, 80))

            if self.is_l10n_do_partner():
                buyer.set_RNCComprador(partner_vat)
            else:
                buyer.set_RNCComprador("")
                buyer.set_IdentificadorExtranjero(partner_vat)

            if self.partner_id.phone:
                buyer.set_ContactoComprador(self.limit(self.partner_id.phone, 80))
            if self.partner_id.email:
                email = self.partner_id.email.lower()
                email = email.strip()
                if re.match("[^@]+@[^@]+\\.[^@]+", email):
                    buyer.set_CorreoComprador(self.limit(email, 80))
            if self.partner_id.street:
                buyer.set_DireccionComprador(self.limit(self.partner_id.street, 100))
            if self.partner_id.res_municipality_id:
                buyer.set_MunicipioComprador(self.partner_id.res_municipality_id.ecf_code)
            if self.partner_id.state_id:
                buyer.set_ProvinciaComprador(self.partner_id.state_id.ecf_code)

            return buyer
        elif l10n_do_ncf_type == '34':
            """Nota de Crédito Electrónica"""
            buyer = classdoc.Comprador()
            buyer.set_RazonSocialComprador(self.limit(self.partner_id.name, 80))

            if self.partner_id.vat:
                buyer.set_RNCComprador(self.partner_id.vat)

            if self.partner_id.email:
                email = self.partner_id.email.lower()
                email = email.strip()
                if re.match("[^@]+@[^@]+\\.[^@]+", email):
                    buyer.set_CorreoComprador(self.limit(email, 80))
            if self.partner_id.street:
                buyer.set_DireccionComprador(self.limit(self.partner_id.street, 100))
            if self.partner_id.res_municipality_id:
                buyer.set_MunicipioComprador(self.partner_id.res_municipality_id.ecf_code)
            if self.partner_id.state_id:
                buyer.set_ProvinciaComprador(self.partner_id.state_id.ecf_code)

            return buyer
        elif l10n_do_ncf_type == '41':
            """Compras Electrónico"""
            if not self.partner_id.vat:
                raise ValidationError(_('The partner has not defined an NIF'))

            buyer = classdoc.Comprador(RNCComprador=self.partner_id.vat,
                                       RazonSocialComprador=self.limit(self.partner_id.name, 150),
                                       )

            if self.partner_id.email:
                email = self.partner_id.email.lower()
                email = email.strip()
                if re.match("[^@]+@[^@]+\\.[^@]+", email):
                    buyer.set_CorreoComprador(self.limit(email, 80))
            if self.partner_id.street:
                buyer.set_DireccionComprador(self.limit(self.partner_id.street, 100))
            if self.partner_id.res_municipality_id:
                buyer.set_MunicipioComprador(self.partner_id.res_municipality_id.ecf_code)
            if self.partner_id.state_id:
                buyer.set_ProvinciaComprador(self.partner_id.state_id.ecf_code)

            return buyer
        elif l10n_do_ncf_type in ['44', '45']:
            """Regímenes Especiales Electrónico y Gubernamental Electrónico"""
            if not self.partner_id.vat:
                raise ValidationError(_('The partner has not defined an NIF'))

            validate_and_dpa()
            buyer = classdoc.Comprador(RNCComprador=self.partner_id.vat,
                                       RazonSocialComprador=self.limit(self.partner_id.name, 150),
                                       )

            if self.partner_id.email:
                email = self.partner_id.email.lower()
                email = email.strip()
                if re.match("[^@]+@[^@]+\\.[^@]+", email):
                    buyer.set_CorreoComprador(self.limit(email, 80))
            if self.partner_id.street:
                buyer.set_DireccionComprador(self.limit(self.partner_id.street, 100))
            if self.partner_id.res_municipality_id:
                buyer.set_MunicipioComprador(self.partner_id.res_municipality_id.ecf_code)
            if self.partner_id.state_id:
                buyer.set_ProvinciaComprador(self.partner_id.state_id.ecf_code)

            return buyer
        elif l10n_do_ncf_type == '46':
            """Comprobante de Exportaciones Electrónico"""
            if not self.partner_id.vat:
                raise ValidationError(_('The partner has not defined an NIF'))

            validate_and_dpa()
            buyer = classdoc.Comprador(RazonSocialComprador=self.limit(self.partner_id.name, 150))
            if self.is_l10n_do_partner() and self.partner_id.vat:
                buyer.set_RNCComprador(self.partner_id.vat)
            elif not self.is_l10n_do_partner() and self.partner_id.vat:
                buyer.set_IdentificadorExtranjero(self.partner_id.vat)

            if self.partner_id.email:
                email = self.partner_id.email.lower()
                email = email.strip()
                if re.match("[^@]+@[^@]+\\.[^@]+", email):
                    buyer.set_CorreoComprador(self.limit(email, 80))
            if self.partner_id.street:
                buyer.set_DireccionComprador(self.limit(self.partner_id.street, 100))
            if self.partner_id.res_municipality_id:
                buyer.set_MunicipioComprador(self.partner_id.res_municipality_id.ecf_code)
            if self.partner_id.state_id:
                buyer.set_ProvinciaComprador(self.partner_id.state_id.ecf_code)
            if self.partner_id.country_id:
                buyer.set_PaisComprador(self.partner_id.country_id.name)

            return buyer
        elif l10n_do_ncf_type == '47':
            """Comprobante para Pagos al Exterior Electrónico"""
            if not self.partner_id.vat:
                raise ValidationError(_('The partner has not defined an NIF'))

            buyer = classdoc.Comprador(RazonSocialComprador=self.limit(self.partner_id.name, 150))

            if self.partner_id.vat:
                buyer.set_IdentificadorExtranjero(self.partner_id.vat)

            return buyer

    def _gen_cedoc(self):
        """ Retorna el elemento raiz de un documento electronico.

            :returns: obj del tipo de documento electronico.
            """

        def prepare_tax_tips_and_xml_amounts(totales_vals):
            l10n_do_ncf_type = self.ncf_type

            # Tax Tip
            # TODO: tener en cuenta tambien para cuando es otra moneda.
            tax_data = self.get_taxed_amount_data()
            total_tax_tips = tax_data["tax_additional"]
            if total_tax_tips and l10n_do_ncf_type not in ("41", "43", "44", "46", "47"):
                totales.set_MontoTotal(totales.get_MontoTotal() + total_tax_tips)
                totales.set_MontoImpuestoAdicional(total_tax_tips)
                imp_ads = classdoc.ImpuestosAdicionales()
                group_data = self._get_taxed_tips_data(cedoc.get_DetallesItems())
                ia = classdoc.ImpuestoAdicional(TipoImpuesto=group_data["001"]['TipoImpuesto'],
                                                TasaImpuestoAdicional=group_data["001"]['TasaImpuestoAdicional'],
                                                OtrosImpuestosAdicionales=group_data["001"][
                                                    'OtrosImpuestosAdicionales'],
                                                )
                imp_ads.add_ImpuestoAdicional(ia)
                totales.set_ImpuestosAdicionales(imp_ads)

            if l10n_do_ncf_type not in ("43", "44", "47"):
                self.xml_amount_tax = totales_vals.get_TotalITBIS()

            self.xml_amount_total = totales_vals.get_MontoTotal()

        l10n_do_ncf_type = self.ncf_type
        if l10n_do_ncf_type in ['31', '32', '41', '43', '44', '45', '46', '47']:
            encabezado = self.gen_encabezado()
            if l10n_do_ncf_type == '31':
                classdoc = E31
                cedoc = classdoc.FacturaCreditoFiscalElectronica(Encabezado=encabezado)
            elif l10n_do_ncf_type == '32':
                classdoc = E32
                cedoc = classdoc.FacturaConsumoElectronica(Encabezado=encabezado)
            elif l10n_do_ncf_type == '41':
                classdoc = E41
                cedoc = E41.ComprasElectronica(Encabezado=encabezado)
            elif l10n_do_ncf_type == '43':
                classdoc = E43
                cedoc = E43.GastosMenoresElectronico(Encabezado=encabezado)
            elif l10n_do_ncf_type == '44':
                classdoc = E44
                cedoc = E44.RegimenesEspecialesElectronico(Encabezado=encabezado)
            elif l10n_do_ncf_type == '45':
                classdoc = E45
                cedoc = E45.GubernamentalElectronico(Encabezado=encabezado)
            elif l10n_do_ncf_type == '46':
                classdoc = E46
                cedoc = E46.ComprobanteExportacionesElectronico(Encabezado=encabezado)
            else:
                classdoc = E47
                cedoc = E47.ComprobantePagosExteriorElectronico(Encabezado=encabezado)

            totales = self.gen_totales(classdoc)
            encabezado.set_Totales(totales)
            is_company_currency = self.is_company_currency()
            if not is_company_currency:
                otra_moneda = self._gen_otra_mondeda(encabezado, classdoc)
                encabezado.set_OtraMoneda(otra_moneda)

            if self.invoice_id:
                cedoc = self._gen_invoice(cedoc, classdoc)

            prepare_tax_tips_and_xml_amounts(totales)
            return cedoc
        elif l10n_do_ncf_type == '33':
            """Nota de Débito Electrónica"""
            classdoc = E33
            encabezado = self.gen_encabezado()
            cedoc = classdoc.NotaDebitoElectronica(Encabezado=encabezado)
            totales = self.gen_totales(classdoc)
            encabezado.set_Totales(totales)
            is_company_currency = self.is_company_currency()
            if not is_company_currency:
                otra_moneda = self._gen_otra_mondeda(encabezado, classdoc)
                encabezado.set_OtraMoneda(otra_moneda)

            if self.invoice_id:
                cedoc = self._gen_invoice(cedoc, classdoc)

            origin_id = self.invoice_id.debit_origin_id
            if not origin_id:
                raise ValidationError(_("Could not found origin document " + origin_id.l10n_latam_document_number))

            prepare_tax_tips_and_xml_amounts(totales)
            self._gen_informacion_referencia(cedoc, classdoc, origin_id)
            return cedoc
        elif l10n_do_ncf_type == '34':
            """Nota de Crédito Electrónica"""
            if not self.invoice_id.l10n_do_origin_ncf:
                raise ValidationError(_("Could not exist origin document"))

            l10n_do_origin_ncf = self.invoice_id.l10n_do_origin_ncf
            origin_id = self.env["account.move"].search([("l10n_latam_document_number", "=", l10n_do_origin_ncf)],
                                                        limit=1)

            if not origin_id:
                raise ValidationError(_("Could not found origin document: " + l10n_do_origin_ncf))

            classdoc = E34
            encabezado = self.gen_encabezado()
            cedoc = classdoc.NotaCreditoElectronica(Encabezado=encabezado)
            totales = self.gen_totales(classdoc)
            encabezado.set_Totales(totales)
            is_company_currency = self.is_company_currency()
            if not is_company_currency:
                otra_moneda = self._gen_otra_mondeda(encabezado, classdoc)
                encabezado.set_OtraMoneda(otra_moneda)

            if self.invoice_id:
                cedoc = self._gen_invoice(cedoc, classdoc)

            prepare_tax_tips_and_xml_amounts(totales)
            self._gen_informacion_referencia(cedoc, classdoc, origin_id)
            return cedoc

    def _generate_barcode(self):
        api_url = self.l10n_do_electronic_stamp

        # Genera código QR
        qr_code = pyqrcode.create(api_url)
        return qr_code.png_as_base64_str(scale=2)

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

        return self.l10n_latam_document_type_id.doc_code_prefix[1:]

    def get_taxed_amount_data(self):
        """ITBIS taxed amount
        According to the DGII, there are three types of amounts taxed by ITBIS:

        18% -- Most common
        16% -- Used on 'healthy products' like Yogurt, coffee and so on.
        0% -- Should be used on exported products

        See Law No. 253-12, art. 343 of dominican Tributary Code for further info
        """
        itbis_group = self.env["account.tax.group"].search(
            [('name', '=', 'ITBIS'),
             ('company_id', 'parent_of', self.company_id.ids),
             ('country_id', '=', self.env.ref("base.do").id)], limit=1)
        isr_group = self.env["account.tax.group"].search(
            [('name', '=', 'ISR'),
             ('company_id', 'parent_of', self.company_id.ids),
             ('country_id', '=', self.env.ref("base.do").id)], limit=1)
        tips_group = self.env["account.tax.group"].search(
            [('name', '=', 'Propina'),
             ('company_id', 'parent_of', self.company_id.ids),
             ('country_id', '=', self.env.ref("base.do").id)], limit=1)

        itbis_data = {
            "total_taxed_amount": 0,
            "18_taxed_base": 0,
            "18_taxed_amount": 0,
            "16_taxed_base": 0,
            "16_taxed_amount": 0,
            "0_taxed_base": 0,
            "0_taxed_amount": 0,
            "exempt_amount": 0,
            "itbis_withholding_amount": 0,
            "isr_withholding_amount": 0,
            "tax_additional": 0,
        }

        tax_data = [
            line.tax_ids.compute_all(
                price_unit=line.price_subtotal,
                currency=line.currency_id,
                product=line.product_id,
                partner=line.move_id.partner_id,
                handle_price_include=False,
            )
            for line in self.invoice_id.invoice_line_ids.filtered(lambda l: l.price_unit >= 0)
        ]

        itbis_data["total_taxed_amount"] = sum(
            line["total_excluded"] for line in tax_data
        )
        l10n_do_ncf_type = self.ncf_type
        for line_taxes in tax_data:
            for tax in line_taxes["taxes"]:
                if not tax["amount"] and l10n_do_ncf_type != "46":
                    itbis_data["exempt_amount"] += tax["base"]

                tax_id = self.env["account.tax"].browse(tax["id"])
                if tax_id.amount == 18 and l10n_do_ncf_type != "46":
                    itbis_data["18_taxed_base"] += tax["base"]
                    itbis_data["18_taxed_amount"] += tax["amount"]
                elif tax_id.amount == 16 and l10n_do_ncf_type != "46":
                    itbis_data["16_taxed_base"] += tax["base"]
                    itbis_data["16_taxed_amount"] += tax["amount"]
                elif tax_id.amount == 0 and l10n_do_ncf_type == "46":
                    itbis_data["0_taxed_base"] += tax["base"]
                    itbis_data["0_taxed_amount"] += tax["amount"]
                elif tax_id.amount < 0 and tax_id.tax_group_id == itbis_group:
                    itbis_data["itbis_withholding_amount"] += tax["amount"]
                elif tax_id.amount < 0 and tax_id.tax_group_id == isr_group:
                    itbis_data["isr_withholding_amount"] += tax["amount"]
                elif tax_id.amount == 10 and tax_id.tax_group_id == tips_group:
                    itbis_data["tax_additional"] += tax["amount"]

        return itbis_data

    def get_payment_type(self):
        """
        Indicates the type of customer payment. Free delivery invoices (code 3)
        are not valid for Crédito Fiscal.

        1 - Al Contado
        2 - Crédito
        3 - Gratuito
        """
        # TODO: evaluate payment type 3 <Gratuito> Check DGII docs
        if not self.invoice_id.invoice_payment_term_id and self.invoice_id.invoice_date_due:
            if (
                    self.invoice_id.invoice_date_due and self.invoice_id.invoice_date
            ) and self.invoice_id.invoice_date_due > self.invoice_id.invoice_date:
                return 2
            else:
                return 1
        elif not self.invoice_id.invoice_payment_term_id:
            return 1
        elif not self.invoice_id.invoice_payment_term_id == self.env.ref(
                "account.account_payment_term_immediate"
        ):
            return 2
        else:
            return 1

    def is_l10n_do_partner(self):
        return self.partner_id.country_id and self.partner_id.country_id == self.env.ref("base.do")

    def is_company_currency(self):
        return self.currency_id == self.company_id.currency_id

    @staticmethod
    def limit(text, limit):
        return (text[:limit - 3] + '...') if len(text) > limit else text

    def _prepare_msg_error_vals(self, data_dict):
        respuesta = data_dict
        code = respuesta.get("valor", "")
        body_message = respuesta.get("description", "")
        message = ("No se pudo firmar el XML: \n " +
                   f"<ul><li>Code: {code}</li><li>Message: {body_message}</li></ul>")
        return message

    def _send_to_netvux(self):
        ceconfig = self.company_id.ecf_config or self.company_id.parent_id.ecf_config
        netvux_api = NETVUXApi(ceconfig)
        return self.receipt_ecf(netvux_api)

    def receipt_ecf(self, netvux_api):
        kernel = netvux_api.authentication()
        if not isinstance(kernel, dict):
            raise ValidationError(kernel)

        if not self.xml_file:
            return False

        try:
            response, vals = netvux_api.receipt_xml_ecf(base64.b64decode(self.xml_file),
                                                        self.xml_file_name,
                                                        kernel)
            if response.status_code == 200:
                data_dict = json.loads(response.text)
                encf = data_dict.get("encf")
                ecf_name = self.company_id.vat + "" + encf
                document_vals = self.default_get(['netvux_warning_message'])
                document_vals['name'] = encf
                document_vals['l10n_do_ecf_sign_date'] = data_dict.get("sign_date")
                document_vals['l10n_do_ecf_send_state'] = data_dict.get("estado")
                document_vals['message_detail_dgii'] = data_dict.get("message_detail_dgii")
                document_vals['l10n_do_ecf_security_code'] = data_dict.get("security_code")
                document_vals['l10n_do_electronic_stamp'] = data_dict.get("electronic_stamp")
                document_vals['sequence_used'] = data_dict.get("sequence_used")
                document_vals['xml_file_name'] = "{}.xml".format(ecf_name)
                response_trackId, vals_trackId = netvux_api.send_ecf_request_xml(encf, kernel)
                if response_trackId.status_code == 200:
                    xml_encoded = bytes(vals_trackId.encode())
                    document_vals["xml_netvux_file"] = base64.b64encode(xml_encoded)
                    self.write(document_vals)
                else:
                    return False

                self.QR_code = self._generate_barcode()
                # if self.l10n_do_ecf_send_state == 'delivered_refused':
                #     self.invoice_id.with_context(
                #         cancelled_by_dgii=True
                #     ).action_cancel_()

                return True
            elif response.status_code in [400, 404, 500]:
                response_text = response.text
                data_dict = json.loads(response_text)
                self.netvux_warning_message = self._prepare_msg_error_vals(data_dict)
                return False

        except requests.exceptions.MissingSchema:
            self.message_detail_dgii = "Wrong external service URL"
            return False

        except requests.exceptions.ConnectionError:
            # VentaX could not send the request
            self.l10n_do_ecf_send_state = "not_sent"

    def _action_request_state_to_netvux(self):
        """
            Actualiza el estado de un ecf enviado previamente.
        """
        ceconfig = self.company_id.ecf_config or self.company_id.parent_id.ecf_config
        netvux_api = NETVUXApi(ceconfig)
        kernel = netvux_api.authentication()
        if not isinstance(kernel, dict):
            raise ValidationError(kernel)

        response = netvux_api.send_ecf_status_request(self.company_id.vat, self.name, kernel)
        if response.status_code == 200:
            vals = json.loads(response.text)
            self.write({"l10n_do_ecf_send_state": vals.get('l10n_do_ecf_send_state'),
                        "message_detail_dgii": vals.get('message_detail_dgii'),
                        })
            return True

    # ===== CRONs =====

    @api.model
    def cron_ecf_invoices_to_sent_netvux(self, max_doc=10):
        """Busca los ecf q estan pendientes por enviar."""

        documents = self.search([('invoice_id', '!=', False),
                                 ('xml_file', '!=', False),
                                 ('l10n_do_ecf_send_state', 'in', ['to_send'])], order='id asc', limit=max_doc)
        for doc in documents:
            doc.action_send_to_netvux()

        _logger.info("##### ENVIANDO ECF A NETVUX")

    @api.model
    def cron_ecf_invoices_pending_send_netvux(self, max_doc=10):
        """Busca los ecf q fueron firmados y pendiente y actualiza su estado."""

        documents = self.search([('invoice_id', '!=', False),
                                 ('l10n_do_ecf_send_state', 'in', ['signed_pending', 'delivered_pending'])],
                                order='id asc', limit=max_doc)
        for doc in documents:
            doc._action_request_state_to_netvux()

        _logger.info("##### CONSULTANDO ESTADO ECF A NETVUX")

    @api.model
    def cron_ecf_invoices_not_sent(self, max_doc=10):
        """Envia a la DGII los ecf q tuvieron problemas o error al enviar por conexion. etc."""
        documents = self.search([('invoice_id', '!=', False),
                                 ('l10n_do_ecf_send_state', 'in', ['not_sent', 'not_found'])],
                                order='id asc', limit=max_doc)
        for doc in documents:
            doc.action_send_to_netvux()

        _logger.info("##### CRON: ENVIADO ECF A DGII")

    @api.model
    def cron_acecf_update_customer_decision_netvux(self, max_doc=10):
        """Busca los ecf con la decision del cliente pendiente y actualiza su estado."""

        ecf_consumer_supplier = self.env.ref("l10n_do_accounting.ecf_consumer_supplier")
        documents = self.search([('invoice_id', '!=', False),
                                 ('l10n_latam_document_type_id', '!=', ecf_consumer_supplier.id),
                                 ('l10n_do_ecf_send_state', 'in', ["delivered_accepted", "conditionally_accepted"]),
                                 ('customer_decision', '=', 'pending')], limit=max_doc)
        for doc in documents:
            ceconfig = doc.company_id.ecf_config or doc.company_id.parent_id.ecf_config
            netvux_api = NETVUXApi(ceconfig)
            kernel = netvux_api.authentication()
            if not isinstance(kernel, dict):
                _logger.info(kernel)
                return

            response, vals = netvux_api.update_customer_decision(doc.company_id.vat, doc.name, kernel)
            if response.status_code == 200:
                vals = json.loads(response.text)
                doc.write({"customer_decision": vals.get('customer_decision'),
                           })
                return True

    @api.model
    def _send_mail(self, max_mails=10, max_dias=1):
        """Envia email al cliente. De forma masiva (cron) o para un solo registro (Bton Send Email).

                """
        if self:
            documents = self
        else:
            date_origen = datetime.now() - timedelta(days=max_dias)
            documents = self.search([
                ('create_date', '>=', date_origen),
                ('l10n_do_ecf_send_state', 'in', ["delivered_accepted", "conditionally_accepted"]),
                ('state_mail', 'not in', ['sent', 'not_mail'])], limit=max_mails)

        _logger.info('\n\n %r \n\n', documents)
        if not documents:
            return

        email_template = self.env.ref('account.email_template_edi_invoice', False)
        if email_template:
            email_template.attachment_ids = [Command.clear()]
        else:
            _logger.warning('El template de factura de email no existe')
            return

        for doc in documents:
            if doc.invoice_id and doc.partner_id and doc.partner_id.email:
                # Adjuntos
                ir_attachment = self.env['ir.attachment'].sudo()
                xml = {'name': str(doc.xml_file_name),
                       'datas': doc.xml_file,
                       'res_id': doc.id,
                       'res_model': self._name,
                       'type': 'binary',
                       }
                xml = ir_attachment.create(xml)
                attachment_ids = []
                if xml:
                    attachment_ids.append(xml.id)

                xml_dgii = {'name': str(doc.xml_dgii_file_name),
                            'datas': doc.xml_dgii_file,
                            'res_id': doc.id,
                            'res_model': self._name,
                            'type': 'binary',
                            }

                xml_response = ir_attachment.create(xml_dgii)
                if xml_response:
                    attachment_ids.append(xml_response.id)

                if attachment_ids:
                    email_template.attachment_ids = [Command.set(attachment_ids)]
                    email_template.subject = "{{ object.company_id.name }} Factura (Ref {{ object.name or 'n/a' }})"
                    (email_template.with_context(type='binary', default_type='binary').
                     send_mail(doc.invoice_id.id, raise_exception=False, force_send=True))

                    # Se eliminan los archivos creados previamente para no generar basura
                    xml.unlink()
                    xml_dgii.unlink()
                    email_template.attachment_ids = [Command.clear()]
                    doc.state_mail = 'sent'
                    doc.message_post(subject='Email', body='Factura enviada')
            else:
                doc.state_mail = 'not_mail'
                doc.message_post(subject='Email', body='Factura No enviada, la empresa no tiene email')

    @api.model
    def cron_arecf_sent_to_api_reception(self, max_doc=10):
        """"""

        documents = self.search([('l10n_do_ecf_send_state', 'in', ["delivered_accepted", "conditionally_accepted"]),
                                 ('acknowledgment_receipt', '=', False),
                                 ('partner_id.use_url', '!=', False)],
                                order='id desc', limit=max_doc)

        for doc in documents:
            ceconfig = doc.company_id.ecf_config or doc.company_id.parent_id.ecf_config
            netvux_api = NETVUXApi(ceconfig)
            route_reception = doc.partner_id.url_reception
            response2, vals2 = netvux_api.send_xml_to_reception(base64.b64decode(doc.xml_netvux_file),
                                                                doc.xml_file_name,
                                                                route_reception,
                                                                )

            # TODO: Si el codigo del acuse de recibo es 0 entonces mostrar un log.
            if response2.status_code == 200:
                response_text = response2.text
                data_dict = xmltodict.parse(response_text)
                doc.acknowledgment_receipt = self._prepare_msg_ARECF_vals(data_dict)
                _logger.info("Recepcionado por parte del receptor.")

    def _prepare_msg_ARECF_vals(self, data_dict):
        response_ac = data_dict.get('ARECF').get('DetalleAcusedeRecibo')
        estado = response_ac.get("Estado")
        return estado


class ECFReference(models.Model):
    _name = 'ecf.reference'
    _description = 'ECF Reference'

    name = fields.Char()
    ref_number = fields.Char(string='Reference Number', required=True)
    ref_date = fields.Datetime(string='Reference Creation Date', required=True)
    ref_reason = fields.Char(string='Reference Reason', required=True)
    company_id = fields.Many2one('res.company', string='Company', required=True)

    def action_view_document_reference(self):
        self.ensure_one()
        ref_number = self.ref_number

        return {
            'type': 'ir.actions.act_window',
            'name': _('Document Reference'),
            'res_model': 'ecf.document',
            'view_mode': 'tree,form',
            'domain': [('name', '=', ref_number)],
        }

    def action_download_file(self):
        """ Download the XML file linked to the document.

        :return: An action to download the attachment.
        """
        self.ensure_one()
        reference_id = self.env["ecf.document"].search([('name', '=', self.ref_number)], limit=1)
        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content/ecf.document/{reference_id.id}/xml_file/?download=true&filename={reference_id.xml_file_name}',
        }
