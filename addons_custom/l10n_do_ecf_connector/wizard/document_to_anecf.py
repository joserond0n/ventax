# -*- coding: utf-8 -*-

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
from ..models import ANECF
from ..netvux_api import NETVUXApi, DGII_VERSION
import requests
import tempfile
import subprocess
import logging
_logger = logging.getLogger(__name__)


class DocumentToANECF(models.TransientModel):
    _name = "ecf.document.to.anecf"
    _description = 'Document to anecf'

    ncf_from = fields.Char()
    ncf_to = fields.Char()
    quantity = fields.Integer(compute="compute_quantity")

    @api.depends("ncf_from", "ncf_to")
    def compute_quantity(self):
        for record in self:
            from_number = int(record.ncf_from[3:])
            to_number = int(record.ncf_to[3:])
            record.quantity = (to_number - from_number) + 1

    @api.model
    def default_get(self, fields_list):
        result = super(DocumentToANECF, self).default_get(fields_list)
        active_id = self.env.context.get('active_id')
        active_model = self.env.context.get('active_model')
        if active_model == 'account.fiscal.sequence':
            document_id = self.env[self.env.context.get('active_model')].browse(active_id)
            result['ncf_from'] = document_id.next_fiscal_number
            result['ncf_to'] = document_id.end_fiscal_number

        return result

    def _gen_anefc_doc(self, ceconfig, document):
        """ Retorna la instancia del elemento raiz de ACECF.

            :returns: obj de AprobacionComercial
            """

        now = fields.Datetime.context_timestamp(
            self.with_context(tz="America/Santo_Domingo"),
            fields.Datetime.now(),
        ).strftime("%d-%m-%Y %H:%M:%S")

        RncEmisor = document.company_id.vat
        CantidadeNCFAnulados = self.quantity
        version = DGII_VERSION
        encabezado = ANECF.Encabezado(Version=version,
                                      RncEmisor=RncEmisor,
                                      CantidadeNCFAnulados=CantidadeNCFAnulados,
                                      FechaHoraAnulacioneNCF=now,
                                      )

        if document._name == "account.fiscal.sequence":
            l10n_do_ncf_type = document.fiscal_type_id.doc_code_prefix[1:]
        else:
            l10n_do_ncf_type = document.l10n_do_fiscal_sequence_id.fiscal_type_id.doc_code_prefix[1:]

        detalleanulacion = ANECF.DetalleAnulacion()
        tabla_rango = ANECF.TablaRangoSecuenciasAnuladaseNCF()
        tabla_rango.add_Secuencias(ANECF.Secuencias(SecuenciaeNCFDesde=self.ncf_from,
                                                    SecuenciaeNCFHasta=self.ncf_to,
                                                    ))
        detalleanulacion.add_Anulacion(ANECF.Anulacion(NoLinea=1,
                                                       TipoeCF=l10n_do_ncf_type,
                                                       CantidadeNCFAnulados=CantidadeNCFAnulados,
                                                       TablaRangoSecuenciasAnuladaseNCF=tabla_rango,
                                                       ))

        return ANECF.AnulacionSecuencias(Encabezado=encabezado, DetalleAnulacion=detalleanulacion)

    def _action_gen_xml_ANECF(self):
        self.ensure_one()
        active_id = self.env.context.get('active_id')
        document_id = self.env[self.env.context.get('active_model')].browse(active_id)
        ceconfig = document_id.company_id.ecf_config
        cedoc = self._gen_anefc_doc(ceconfig, document_id)
        file = tempfile.NamedTemporaryFile(delete=False)
        file.write(b'<?xml version="1.0" encoding="utf-8"?>')
        cedoc.export(file, 0, namespacedef_="", pretty_print=False)
        file.write(b'\n')
        file.close()
        xml_name = "ANECF.xml"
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

    def send_ANECF(self):
        """ """

        active_id = self.env.context.get('active_id')
        active_model = self.env.context.get('active_model')
        document_id = self.env[active_model].browse(active_id)
        company_id = document_id.company_id
        ceconfig = company_id.ecf_config
        netvux_api = NETVUXApi(ceconfig)

        if not company_id.ecf_config:
            msg = _("Must be selected an Environment in a Company.")
            _logger.error(msg)
            return False

        kernel = netvux_api.authentication()
        if not isinstance(kernel, dict):
            raise ValidationError(kernel)

        xml_encoded, xml_name = self._action_gen_xml_ANECF()

        try:
            response, vals = netvux_api.send_anecf_submit_request(xml_encoded, xml_name=xml_name, kernel=kernel)
            if response.status_code == 200:
                if active_model == 'account.move':
                    document_id.action_cancel_()

                return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'type': 'info',
                        'sticky': True,
                        'message': "%s" % vals,
                    }
                }
            elif response.status_code == 400:
                response_text = response.text
                raise ValidationError(response_text)
                _logger.error(response_text)
                return False
            # if response.status_code == 401:
            #     _logger.error("Service Unauthorized")
            #     return False
        except requests.exceptions.MissingSchema:
            _logger.error("Wrong external service URL")
            return False

        except requests.exceptions.ConnectionError:
            _logger.error("Wrong external service URL")
            return False
