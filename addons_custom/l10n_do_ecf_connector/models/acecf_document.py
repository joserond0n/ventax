# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError
from . import ACECF
from lxml import etree
from ..netvux_api import NETVUXApi
import subprocess
import tempfile
import base64
import logging
import requests
import xmltodict

_logger = logging.getLogger(__name__)
parser = etree.XMLParser(remove_blank_text=True)


class ACECFDocument(models.TransientModel):
    _name = 'acecf.document'
    _description = 'ACECF Document'
    _order = "date_issue desc, id desc"

    name = fields.Char(string='e-NCF', readonly=True)
    invoice_id = fields.Many2one('account.move', string='Invoice', readonly=True,
                                 required=True, index=True)
    company_id = fields.Many2one('res.company', string='Company', required=True)
    company_currency_id = fields.Many2one(
        string='Company Currency',
        related='company_id.currency_id', readonly=True,
    )
    currency_id = fields.Many2one('res.currency', readonly=True, string='Currency')
    partner_id = fields.Many2one('res.partner', string='Partner', readonly=True)
    xml_amount_total = fields.Monetary('Amount Total')

    # Commercial Approved
    xml_commercial_approval_file = fields.Binary(attachment=True, string="Commercial Approval File", copy=False,
                                                 help="This field holds the XML file generated and signed by system")
    xml_commercial_approval_file_name = fields.Char("Name of XML Commercial Approval File")
    xml_dgii_acecf_file = fields.Binary(string="XML ACECF DGII File", attachment=True, copy=False)
    xml_dgii_acecf_file_name = fields.Char(string="Nombre Archivo XML", copy=False)
    message_detail_dgii_acecf = fields.Text(string="Message Detail DGII ACECF", copy=False)
    l10n_do_acecf_send_state = fields.Selection(selection=[('pending', 'Pending'),
                                                           ('accepted', 'Accepted'),
                                                           ('reject', 'Reject')],
                                                string="ACECF Send State", copy=False, required=True, readonly=True,
                                                default="pending", tracking=True)
    reject_reason = fields.Text()
    date_issue = fields.Date(string="Fecha emisión del documento", copy=False)
    invoice_date = fields.Date(copy=False)
    state_inv_supplier = fields.Selection(
        [('1', 'Aceptado'),
         ('2', 'Rechazado'),
         ], string="Respuesta cliente", default="1")

    def _action_gen_xml_ACECF(self):
        self.ensure_one()
        cedoc = self._gen_acefc_doc()
        file = tempfile.NamedTemporaryFile(delete=False)
        file.write(b'<?xml version="1.0" encoding="utf-8"?>')
        cedoc.export(file, 0, namespacedef_="", pretty_print=False)
        file.write(b'\n')
        file.close()
        xml_name = "{}.xml".format((self.partner_id.vat or '') + self.name)
        args = 'mv ' + file.name
        args = args.split()
        signed_filename = "/tmp/" + xml_name
        args.append(signed_filename)
        subprocess.run(args)
        xml_f = open(signed_filename, 'rb')
        xml_file = xml_f.read()
        xml_encoded = bytes(xml_file)
        subprocess.call(['rm', '-f', signed_filename])
        xml_f.close()
        return (xml_encoded, xml_name)

    def _gen_acefc_doc(self):
        """ Retorna la instancia del elemento raiz de ACECF.

            :returns: obj de AprobacionComercial
            """
        ceconfig = self.company_id.ecf_config
        now = fields.Datetime.context_timestamp(
            self.with_context(tz="America/Santo_Domingo"),
            fields.Datetime.now(),
        ).strftime("%d-%m-%Y %H:%M:%S")

        version = ceconfig.ce_version
        state = self.state_inv_supplier
        detalle_aprobacion_comercial = ACECF.DetalleAprobacionComercial(Version=version.name,
                                                                        RNCEmisor=self.partner_id.vat,
                                                                        eNCF=self.name,
                                                                        FechaEmision=self.invoice_date,
                                                                        MontoTotal=self.xml_amount_total,
                                                                        RNCComprador=self.company_id.vat,
                                                                        Estado=int(state),
                                                                        FechaHoraAprobacionComercial=now,
                                                                        )
        if self.state_inv_supplier == '2':
            detalle_aprobacion_comercial.set_DetalleMotivoRechazo(self.reject_reason or 'S/D')

        return ACECF.AprobacionComercial(DetalleAprobacionComercial=detalle_aprobacion_comercial)

    def send_ACECF(self):
        company_id = self.company_id
        if not company_id.ecf_config:
            msg = _("Must be selected an Environment in a Company.")
            _logger.error(msg)
            return False

        ceconfig = self.company_id.ecf_config
        netvux_api = NETVUXApi(ceconfig)

        kernel = netvux_api.authentication()
        if not isinstance(kernel, dict):
            raise ValidationError(kernel)

        xml_encoded, xml_name = self._action_gen_xml_ACECF()

        try:
            response, vals = netvux_api.send_commercial_approved(xml_encoded, xml_name, kernel)
            if response.status_code in (200, 400):
                data_dict = xmltodict.parse(vals)
                _logger.info(data_dict)
                l10n_do_acecf_send_state = data_dict.get('MensajeEnviado').get('estado')
                message = data_dict.get('MensajeEnviado').get('mensaje')
                self.write({'l10n_do_acecf_send_state': l10n_do_acecf_send_state,
                            'xml_dgii_acecf_file_name': 'ACECF_%s.xml' % self.name,
                            'xml_dgii_acecf_file': base64.b64encode(bytes(vals.encode('utf-8'))),
                            'message_detail_dgii_acecf': message,
                            'xml_commercial_approval_file': base64.b64encode(xml_encoded),
                            'xml_commercial_approval_file_name': xml_name,
                            })

                # TODO: Aqui enviar a ruta de ACECF del receptor.
                if self.partner_id.route_acecf:
                    route_acecf = self.partner_id.route_acecf
                    response2, vals2 = netvux_api.send_xml_to_acecf(base64.b64decode(self.xml_file),
                                                                    self.xml_file_name,
                                                                    route_acecf,
                                                                    )
                    if response2.status_code == 200:
                        _logger.info("Enviado y recepcionado por parte del receptor.")

                return True
            if response.status_code == 404:
                _logger.error("Service Unauthorized")
                response_text = response.text
                raise ValidationError(response_text)
        except requests.exceptions.MissingSchema:
            _logger.error("Wrong external service URL")
            return False

        except requests.exceptions.ConnectionError:
            _logger.error("Wrong external service URL")
            return False
