{
    "name": "AI Ollama",
    "summary": "Add Ollama as an AI provider for Odoo AI agents",
    "version": "19.0.1.0.0",
    "category": "Productivity",
    "author": "Hoang Minh Hieu",
    "license": "LGPL-3",
    "depends": ["ai_app"],
    "data": [
        "data/ir_config_parameter.xml",
        "views/res_config_settings_views.xml",
    ],
    "installable": True,
    "application": False,
    'images': ['static/description/main_screenshot.png'],
}
