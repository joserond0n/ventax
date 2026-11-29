# -*- coding: utf-8 -*-
{
    "name": "Facturacion en linea República Dominicana ECF - VentaX Partner VentaX",
    "version": "16.0.1.0.0",
    "category": "DGII",
    "summary": """
        Comprobantes Electrónicos en linea para República Dominicana - VentaX.
     """,
    'author': "AR Multiservices Int. S.R.L",
    "website": "https://www.ventax.ne.do",
    "depends": ["contacts", "uom", "l10n_do_accounting"],
    "data": [
        "data/ir_cron_data.xml",
        "data/ir_action_data.xml",
        'data/res_country_state_data.xml',
        'data/res.municipality.csv',
        'data/uom_data.xml',
        "security/ir.model.access.csv",
        "views/ecf_document_views.xml",
        "views/ecf_settings_views.xml",
        "views/account_move_views.xml",
        "views/res_company_views.xml",
        "views/report_invoice.xml",
        'views/res_partner_views.xml',
        'views/product_uom_views.xml',
        'views/account_tax_views.xml',
        'views/res_config_settings_view.xml',
        'wizard/document_to_anecf_views.xml',
        'views/account_fiscal_sequence_views.xml',
    ],
    "python": [
        'lxml',
        'pyOpenSSL',
        'pyqrcode',
        'pypng',
    ],
    "license": "LGPL-3",
    "application": True,
}
