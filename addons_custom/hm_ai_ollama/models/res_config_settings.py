from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    ollama_enabled = fields.Boolean(
        string="Enable Ollama provider",
        compute="_compute_ollama_enabled",
        readonly=False,
        groups="base.group_system",
    )
    ollama_base_url = fields.Char(
        string="Ollama base URL",
        config_parameter="hm_ai_ollama.base_url",
        readonly=False,
        groups="base.group_system",
    )
    ollama_key = fields.Char(
        string="Ollama API key",
        config_parameter="hm_ai_ollama.api_key",
        readonly=False,
        groups="base.group_system",
    )

    def _compute_ollama_enabled(self):
        for record in self:
            record.ollama_enabled = bool(record.ollama_base_url)
