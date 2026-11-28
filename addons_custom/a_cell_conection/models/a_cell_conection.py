from odoo import models, fields

class AccountMove(models.Model):
    _inherit = 'account.move'

    cchoja_entrada = fields.Char(string="Hoja de Entrada")
    ccnumero_orden = fields.Char(string="Número de Orden")
    ccnumero_pedido = fields.Char(string="Número de Pedido")
    ccnombre_localidad = fields.Char(string="Nombre de Localidad")
    ccnombre_ingeniero = fields.Char(string="Nombre de Ingeniero")
    cctipo_trabajo = fields.Char(string="Tipo de Trabajo")
    ccbrigada_asignada = fields.Char(string="Brigada Asignada")
    ccinspector = fields.Char(string="Inspector del Trabajo")