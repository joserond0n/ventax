# -*- coding: utf-8 -*-

import requests
import json
import logging
_logger = logging.getLogger(__name__)
DGII_VERSION = '1.0'
DGII_NAMESPACE_URL = 'https://dgii.gov.do/cicloContribuyente/facturacion/comprobantesFiscalesElectronicosE-CF/Documentacin%20sobre%20eCF/Formatos%20XML/Formato%20Comprobante%20Fiscal%20Electr%C3%B3nico%20(e-CF)%20V1.0.pdf'


# Communication with third parties


class NETVUXApi:

    def __init__(self, ecf_config):
        self.ecf_config = ecf_config
        self.user = ecf_config.user
        self.key = ecf_config.key
        self.rnc = ecf_config.rnc
        self.subdomain = 'sandbox' if self.ecf_config.company_id.l10n_do_netvux_test_env else 'api'

    def authentication(self):
        subdomain = self.subdomain
        environment = self.ecf_config.environment
        api_url = "https://{}.netvux.com/{}/api/Autenticacion".format(subdomain, environment)
        headers = {
            'Authorization': 'Bearer {}'.format(self.key),
        }
        data = {
            'user': self.user or '',
            'rnc': self.rnc,
        }

        response = requests.post(api_url, headers=headers, data=data)
        if response.status_code == 200:
            return json.loads(response.text)
        elif response.status_code == 404:
            response_text = response.text
            _logger.error(response_text)
            # return response_text
            return "Service Not Found"
        elif response.status_code == 500:
            response_text = response.text
            _logger.error(response_text)
            return "Internal Server Error:"
            # return response_text

    def receipt_xml_ecf(self, signed_file, file_name, kernel):
        headers = {
            "accept": 'application/json',
            'Authorization': 'Bearer {}'.format(kernel.get('token', '')),
        }
        subdomain = self.subdomain
        environment = self.ecf_config.environment
        api_url = 'https://{}.netvux.com/{}/api/ecf'.format(subdomain, environment)
        files = {
            'xml': (file_name, signed_file.decode(), 'text/xml'),
        }
        response = requests.post(api_url, headers=headers, files=files)
        try:
            vals = response.text
        except (
                ValueError,
                TypeError,
                SyntaxError,
        ):  # could not parse a dict from response text
            vals = {}

        return response, vals

    def send_ecf_request_xml(self, trackId, kernel):
        """Consulta XML."""

        subdomain = self.subdomain
        environment = self.ecf_config.environment
        headers = {
            "accept": 'application/xml',
            'Authorization': 'Bearer {}'.format(kernel.get('token', '')),
        }
        api_url = 'https://{}.netvux.com/{}/api/TrackId?TrackId={}'.format(subdomain, environment, trackId)
        response = requests.post(api_url, headers=headers)

        try:
            vals = response.text
        except (
                ValueError,
                TypeError,
                SyntaxError,
        ):  # could not parse a dict from response text
            vals = {}

        return response, vals

    def send_ecf_status_request(self, rncemisor, ncfelectronico, kernel):
        subdomain = self.subdomain
        environment = self.ecf_config.environment
        headers = {
            "accept": 'application/json',
            'Authorization': 'Bearer {}'.format(kernel.get('token', '')),
        }
        data = {
            'rncemisor': rncemisor,
            'ncfelectronico': ncfelectronico,
        }

        api_url = 'https://{}.netvux.com/{}/api/consultaestado'.format(subdomain, environment)
        response = requests.post(api_url, headers=headers, data=data)
        return response

    def send_commercial_approved(self, xml_encoded, xml_name, kernel):
        """Envia un xml de Aprobacion Comercial a NETVUX.

            :param bytes xml_encoded: Contenido del xml.
            :param str xml_name: Nombre fichero xml.
            :param dict kernel: Diccionario de autenticacion.

            :returns: tuple (response, vals)
            """
        header = {
            "accept": 'application/json',
            'Authorization': 'Bearer {}'.format(kernel.get('token', '')),
        }
        subdomain = self.subdomain
        environment = self.ecf_config.environment
        files = {
            'xml': (xml_name, xml_encoded.decode(), 'text/xml'),
        }
        api_url = 'https://{}.netvux.com/{}/api/acecf'.format(subdomain, environment)
        response = requests.post(api_url, headers=header, files=files)
        try:
            vals = response.text
        except (
                ValueError,
                TypeError,
                SyntaxError,
        ):  # could not parse a dict from response text
            vals = {}

        return response, vals

    def update_customer_decision(self, rncemisor, ecf, kernel):
        """Consulta XML."""

        headers = {
            "accept": 'application/xml',
            'Authorization': 'Bearer {}'.format(kernel.get('token', '')),
        }
        subdomain = self.subdomain
        api_url = 'https://{}.netvux.com/api/CustomerDecision?rncemisor={}&ecf={}'.format(subdomain, rncemisor, ecf)
        response = requests.post(api_url, headers=headers)

        try:
            vals = response.text
        except (
                ValueError,
                TypeError,
                SyntaxError,
        ):  # could not parse a dict from response text
            vals = {}

        return response, vals

    def send_anecf_submit_request(self, xml_encoded, xml_name, kernel):
        """Servicio web responsable de recibir y anular los rangos de secuencias no utilizados
        (e‐NCF) a través de un XML de solicitud que contiene el código de comprobante
        electrónico, una serie de rangos, desde y hasta, así como un token asociado a una
        sesión válida.

            :param bytes xml_encoded: Contenido del xml.
            :param str xml_name: Nombre fichero xml.
            :param dict kernel: Diccionario de autenticacion.
            :returns: tuple (response, vals)
            """
        headers = {
            "accept": 'application/xml',
            'Authorization': 'Bearer {}'.format(kernel.get('token', '')),
        }
        subdomain = self.subdomain
        env = self.ecf_config.environment
        files = {
            'xml': (xml_name, xml_encoded.decode(), 'text/xml'),
        }
        api_url = 'https://{}.netvux.com/{}/api/AnularRango'.format(subdomain, env)
        response = requests.post(api_url, headers=headers, files=files)
        try:
            vals = response.text
        except (
                ValueError,
                TypeError,
                SyntaxError,
        ):  # could not parse a dict from response text
            vals = {}

        return response, vals

    def request_service_by_rnc(self, rnc, kernel):
        """Retorna las URLs de los servicios de recepción de eCF,
            aprobación comercial y autenticación (Opcional) de un
            contribuyente en particular, siempre y cuando este autorizado
            como electrónico. """

        headers = {
            "accept": 'application/xml',
            'Authorization': 'Bearer {}'.format(kernel.get('token', '')),
        }
        subdomain = self.subdomain
        api_url = 'https://{}.netvux.com/api/obtenerdirectorioporrnc?rnc={}'.format(subdomain, rnc)
        response = requests.post(api_url, headers=headers)
        try:
            vals = response.text
        except (
                ValueError,
                TypeError,
                SyntaxError,
        ):  # could not parse a dict from response text
            vals = {}

        return response, vals

    # === Comunicación Emisor-Receptor ===#
    def send_xml_to_reception(self, xml_encoded, xml_name, route_reception):
        """ Envia un eCF y en respuesta recibe un acuse de recibo de este en formato XML.

            :param bytes xml_encoded: Contenido del xml.
            :param str xml_name: Nombre fichero xml.
            :returns: tuple (response, vals)
            """
        headers = {
            "accept": 'application/xml',
        }
        files = {
            'xml': (xml_name, xml_encoded.decode(), 'text/xml'),
        }
        api_url = route_reception
        response = requests.post(api_url, headers=headers, files=files)
        try:
            vals = response.text
        except (
                ValueError,
                TypeError,
                SyntaxError,
        ):  # could not parse a dict from response text
            vals = {}

        return response, vals

    def send_xml_to_acecf(self, xml_encoded, xml_name, route_acecf):
        """ Envia una aprobación comercial y en respuesta recibe un 200 o 400 según la satisfacción.

            :param bytes xml_encoded: Contenido del xml.
            :param str xml_name: Nombre fichero xml.
            :returns: tuple (response, vals)
            """
        headers = {
            "accept": 'application/xml',
        }
        files = {
            'xml': (xml_name, xml_encoded.decode(), 'text/xml'),
        }
        api_url = route_acecf
        response = requests.post(api_url, headers=headers, files=files)
        try:
            vals = response.text
        except (
                ValueError,
                TypeError,
                SyntaxError,
        ):  # could not parse a dict from response text
            vals = {}

        return response, vals
