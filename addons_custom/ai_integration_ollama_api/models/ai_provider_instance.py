from odoo import models, fields, api, _
from odoo.exceptions import UserError
import requests

class OllamaAIProviderInstance(models.Model):
    """Extends ai.provider.instance to add Ollama-specific behavior and fields."""
    _inherit = 'ai.provider.instance'
    _description = 'Ollama AI Provider Instance'

    provider_type = fields.Selection(
        selection_add=[('ollama', 'Ollama')],
        ondelete={'ollama': 'set default'}
    )

    @api.onchange('provider_type')
    def _onchange_provider_type(self):
        if self.provider_type == 'ollama':
            if not self.host:
                self.host = 'http://localhost:11434'
        else:
            # Limpiar campos específicos de Ollama
            self.update({
                'num_ctx': 0,
                'temperature': 0.7,
                'top_p': 0.9,
                'top_k': 40,
                'repeat_penalty': 1.1,
                'model_name': False,
            })

    host = fields.Char(
        default='http://localhost:11434',
        help='Ollama server host URL (ej: http://localhost:11434)'
    )

    def test_connection(self):
        """Test connection to Ollama server."""
        self.ensure_one()
        if self.provider_type != 'ollama':
            return super().test_connection() if hasattr(super(OllamaAIProviderInstance, self), 'test_connection') else None

        try:
            response = requests.get(f'{self.host}/api/tags', timeout=10)
            response.raise_for_status()

            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Éxito'),
                    'message': _('Conexión exitosa con el servidor Ollama'),
                    'sticky': False,
                    'type': 'success',
                }
            }
        except Exception as e:
            raise UserError(_('Fallo en la prueba de conexión: %s') % str(e))

    def sync_models(self):
        """Synchronize models from Ollama server."""
        self.ensure_one()
        if self.provider_type != 'ollama':
            return super().sync_models() if hasattr(super(), 'sync_models') else None

        # El resto del método sync_models se mantiene igual al que tenías (o usa el de ollama_provider.py)
        # Por simplicidad, llamamos al método del provider si existe
        provider = self.env['ai.provider.ollama'].search([], limit=1)
        if provider:
            return provider.sync_models(self)
        raise UserError(_('No se encontró el proveedor Ollama'))