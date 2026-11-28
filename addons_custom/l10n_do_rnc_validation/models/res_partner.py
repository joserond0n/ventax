import json
import logging
import requests

from odoo import models, api, _
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)

try:
    from stdnum.do import rnc, cedula
except (ImportError, IOError) as err:
    _logger.debug(err)


class ResPartner(models.Model):
    _inherit = "res.partner"
    _rec_names_search = ['name', 'vat']

    API_URL = "https://api.indexa.do/api/rnc"
    API_TOKEN = "armultis"
    DGII_FILE_PATH = "/opt/ventax25/ventax25-server/addons-ecf/DGII_RNC.TXT"

    def _search_in_dgii_file(self, vat):
        """
        Busca el RNC/Cédula en el archivo DGII_RNC.TXT.

        :param vat: Número de RNC/Cédula a buscar.
        :return: Diccionario con la información si lo encuentra, None si no.
        """
        try:
            with open(self.DGII_FILE_PATH, "r", encoding="utf-8") as file:
                for line in file:
                    parts = line.strip().split("|")
                    if parts and parts[0].strip() == vat:
                        return {
                            "name": parts[1].strip(),
                            "vat": vat,
                            "is_company": len(vat) == 9,
                        }
        except FileNotFoundError:
            _logger.warning(f"El archivo {self.DGII_FILE_PATH} no se encontró.")
        except Exception as e:
            _logger.error(f"Error al leer el archivo DGII: {e}")
        return None

    @api.model
    def get_contact_data(self, vat):
        """
        Obtiene los datos fiscales de un contacto desde la API Indexa.

        :param vat: Número de RNC/Cédula a consultar.
        :return: JSON con los datos fiscales del contacto.
        """
        if vat and vat.isdigit():
            try:
                _logger.info(f"Solicitando datos fiscales para el RNC/Cédula: {vat}")

                headers = {"x-access-token": self.API_TOKEN}
                response = requests.get(self.API_URL, params={"rnc": vat}, headers=headers, timeout=10)

                if response.status_code == 200:
                    return response.json()
                else:
                    _logger.warning(f"Error en la respuesta de la API ({response.status_code}): {response.text}")
                    return {"status": "error", "data": []}
            except requests.exceptions.RequestException as e:
                _logger.error(f"Error de conexión con la API Indexa: {e}")
                return {"status": "error", "data": []}
        return False

    @api.model
    def validate_rnc_cedula(self, number):
        """
        Valida un RNC/Cédula y obtiene los datos desde el archivo DGII, la API Indexa o la DGII.

        :param number: RNC/Cédula a validar.
        :return: Diccionario con la información validada del contacto.
        """
        company_id = self.env.user.company_id

        if (
            number
            and number.isdigit()
            and len(number) in (9, 11)
            and company_id.l10_do_can_validate_rnc
        ):
            result = {}
            is_rnc = len(number) == 9

            # Verifica si ya existe el contacto en VentaX
            existing_contact = self.search([("vat", "=", number), ("parent_id", "=", False)], limit=1)
            if existing_contact:
                raise UserError(_("RNC/Cédula %s ya está asignado a %s") % (number, existing_contact.name))

            # Validación estructural del número
            try:
                rnc.validate(number) if is_rnc else cedula.validate(number)
            except Exception:
                _logger.warning(f"RNC/Cédula inválido: {number}")

            # 🔹 **PRIMERA CONSULTA: Archivo DGII**
            file_data = self._search_in_dgii_file(number)
            if file_data:
                _logger.info(f"Datos encontrados en DGII_RNC.TXT para {number}: {file_data}")
                return file_data

            # 🔹 **SEGUNDA CONSULTA: API Indexa**
            partner_data = self.get_contact_data(number)
            if partner_data and partner_data.get("data"):
                data = partner_data["data"][0]
                result["name"] = data.get("business_name")
                result["ref"] = data.get("tradename")
                result["vat"] = number
                result["phone"] = data.get("phone", "")
                result["street"] = ", ".join(filter(None, [data.get("street"), data.get("street_number"), data.get("sector")]))
                result["is_company"] = is_rnc
                return result

            # 🔹 **TERCERA CONSULTA: DGII (última opción)**
            try:
                dgii_data = rnc.check_dgii(number)
                if dgii_data:
                    result["name"] = dgii_data.get("name", False)
                    result["vat"] = dgii_data.get("rnc")
                    result["is_company"] = is_rnc
                else:
                    result["vat"] = number
            except Exception:
                _logger.warning(f"No se encontraron datos en DGII para el RNC/Cédula: {number}")

            return result

    def _get_updated_vals(self, vals):
        """
        Obtiene los valores actualizados de un contacto al crearlo o modificarlo.

        :param vals: Diccionario con los valores ingresados.
        :return: Diccionario con los valores actualizados.
        """
        new_vals = {}
        if "vat" in vals or "name" in vals:
            vat = vals.get("vat") or vals.get("name")
            if vat:
                validated_data = self.with_context(model=self._name).validate_rnc_cedula(vat)
                if validated_data:
                    new_vals.update(validated_data)
                    new_vals["company_type"] = "company" if validated_data.get("is_company", False) else "person"
        return new_vals

    @api.model_create_multi
    def create(self, vals_list):
        """
        Crea un nuevo contacto, validando sus datos fiscales automáticamente.

        :param vals_list: Lista de diccionarios con los valores de los contactos.
        :return: Objeto creado en VentaX.
        """
        for vals in vals_list:
            vals.update(self._get_updated_vals(vals))
        return super(ResPartner, self).create(vals_list)

    @api.model
    def name_create(self, name):
        """
        Crea un contacto con solo ingresar un nombre o un RNC/Cédula.

        :param name: Nombre o RNC/Cédula ingresado por el usuario.
        :return: Objeto creado o encontrado en VentaX.
        """
        if self._context.get("install_mode", False):
            return super(ResPartner, self).name_create(name)

        if name.isdigit():
            existing_partner = self.search([("vat", "=", name)], limit=1)
            if existing_partner:
                return existing_partner.name_get()[0]
            else:
                new_partner = self.create({"vat": name})
                return new_partner.name_get()[0]
        else:
            return super(ResPartner, self).name_create(name)
