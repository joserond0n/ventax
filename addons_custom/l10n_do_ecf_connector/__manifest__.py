# -*- coding: utf-8 -*-
{
    "name": "Facturación en linea República Dominicana ECF - VentaX",
    "version": "18.0.4.0.0",
    "category": "DGII",
    "summary": """
        Comprobantes Electrónicos en linea para República Dominicana - VentaX.
     """,
    'author': "AR Multiservices Int. SRL",
    "website": "https://www.ventax.net.do",
    "depends": ["contacts", "uom", "l10n_do_accounting"],
    "data": [
        "data/ir_cron_data.xml",
        "data/ir_action_data.xml",
        'data/res_country_state_data.xml',
        'data/res.municipality.csv',
        'data/uom_data.xml',
        "security/ir.model.access.csv",
        "security/ecf_security.xml",
        "views/ecf_document_views.xml",
        "views/ecf_settings_views.xml",
        "views/account_move_views.xml",
        "views/account_tax_group_views.xml",
        "views/res_company_views.xml",
        "views/report_invoice.xml",
        'views/res_partner_views.xml',
        'views/product_uom_views.xml',
        'views/account_tax_views.xml',
        'views/res_config_settings_view.xml',
        'wizard/document_to_anecf_views.xml',
        'wizard/l10n_do_invoice_recreate_wizard_views.xml',
        'views/account_fiscal_sequence_views.xml',
    ],
    "assets": {
        'web.assets_backend': [
            'l10n_do_ecf_connector/static/src/components/**/*',
        ],
    },
    "python": [
        'lxml',
        'pyOpenSSL',
        'pyqrcode',
        'pypng',
    ],
    "license": "LGPL-3",
    "application": True,
    "post_init_hook": "_l10n_do_edi_post_init",
}
