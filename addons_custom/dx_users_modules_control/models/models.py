# -*- coding: utf-8 -*-

from odoo import models, _, api
from odoo.exceptions import UserError
import requests
import json
import os

import logging

_logger = logging.getLogger(__name__)

module_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
config_path = os.path.join(module_dir, 'config.json')
if not os.path.exists(config_path):
    config_path = os.path.join(os.path.dirname(__file__), 'config.json')

config_file = open(config_path)
confs = json.load(config_file)


def checker(self, tocheck):
    db_name = self.env.cr.dbname
    url = confs["backend"] + "/dx_saas_check"
    headers = {'content-type': 'application/json'}
    data = json.dumps({"tocheck": tocheck, "db": db_name})
    req = requests.post(url, headers=headers, data=data)
    resp = req.json()
    if resp["result"].get("data"):
        return resp["result"]["data"]
    else:
        raise UserError(_("Could not validate you database"))


class Users(models.Model):
    _name = 'res.users'
    _inherit = ['res.users']

    @api.model_create_multi
    def create(self, vals_list):
        res = super(Users, self).create(vals_list)
        source = checker(self, "users")
        users_count = 0
        users = self.env["res.users"].sudo().search([('active', '=', True)])
        for user in users:
            if user.has_group('base.group_user') and user.id != 4:
                users_count += 1
        if users_count > source:
            raise UserError(
                _("SU CANTIDAD DE USUARIO CONTRATADA YA FUE ASIGNADOS, Esa cantidad eran %s Usuarios Activos y el usuario Administrador (Su Usuario)"
                  " La propuesta acordada fue de %s  Usuarios, si desea agregar adicionales debe comunicarse con nuestro equipo de ventas SALES@ARMULTIS.COM")
                % (users_count - 1, source))
        return res


class Module(models.Model):
    _name = 'ir.module.module'
    _inherit = ['ir.module.module']

    def button_install(self):
        from_host = self._context.get('check_install_module', False)
        if from_host is False:
            source = checker(self, "modules")
            if "all" not in source:
                for module in self:
                    if module.name not in source:
                        raise UserError(_("Modulo %s NO ESTA CONTRATADO para su sistema, si desea integrar el uso de esta funcionalidad por favor comunicarse con nuestro equipo SALES@ARMULTIS.COM indicandonos el ID de su contrato para asistirle de manera eficiente.") % module.name)
        return super(Module, self).button_install()

    def button_immediate_install(self):
        from_host = self._context.get('check_install_module', False)
        if from_host is False:
            source = checker(self, "modules")
            if "all" not in source:
                for module in self:
                    if module.name not in source:
                        raise UserError(_("Modulo %s NO ESTA CONTRATADO para su sistema, si desea integrar el uso de esta funcionalidad por favor comunicarse con nuestro equipo SALES@ARMULTIS.COM indicandonos el ID de su contrato para asistirle de manera eficiente.") % module.name)
        return super(Module, self).button_immediate_install()

    def module_uninstall(self):
        for module in self:
            if confs["enabled"] == "True" and module.name == "dx_users_modules_control":
                raise UserError(_("You can not uninstall this module"))
        else:
            return super(Module, self).module_uninstall()
