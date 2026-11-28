# -*- coding: utf-8 -*-
import logging
import json
from odoo import http
import os


_logger = logging.getLogger(__name__)

module_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
config_path = os.path.join(module_dir, 'config.json')
if not os.path.exists(config_path):
    config_path = os.path.join(os.path.dirname(__file__), 'config.json')

config_file = open(config_path)
confs = json.load(config_file)


class DxControlUsersAndModules(http.Controller):
    @http.route('/dx_install_modules', type='json', auth="public", methods=['POST'], csrf=False)
    def install_modules(self):
        try:
            ip_address = http.request.httprequest.environ['REMOTE_ADDR']
            if ip_address in confs["backend"] or ip_address == '127.0.0.1':
                data = json.loads(http.request.httprequest.data)
                modules = data["params"]["modules"]
                for module in modules:
                    http.request.env['ir.module.module'].sudo().search([('name', '=', module)],
                                            limit=1).with_context(check_install_module=True).button_immediate_install()
                return {"status": "success", "code": 200}
            else:
                return {"status": "error", "code": 401, "message": ip_address}
        except Exception as e:
            return {"status": "error", "code": 404, "message": e}
