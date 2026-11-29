# -*- coding: utf-8 -*-

{
    "name": "Fiscal Accounting ECF (Rep. Dominicana)",
    "summary": """
        Este módulo implementa la administración y gestión de los números de
        comprobantes fiscales ECF de la DGII en la República Dominicana.""",
    "author": "VentaX partnership with Adel Networks S,R,L",
    "website": "https://ventax.armultis.com",
    "category": "Localization",
    "license": "LGPL-3",
    "version": "16.0.1.0.0",
    "depends": ["l10n_do", "account_debit_note"],
    "data": [
        "security/res_groups.xml",
        "security/ir.model.access.csv",
        "data/l10n_latam.document.type.csv",
        "wizard/account_move_reversal_views.xml",
        "views/account_move_tax_views.xml",
        "views/account_tax_views.xml",
        "wizard/account_debit_note_views.xml",
        "wizard/account_move_cancel_views.xml",
        "wizard/account_fiscal_sequence_validate_wizard_views.xml",
        "views/account_fiscal_sequence_views.xml",
        "views/res_config_settings_view.xml",
        "views/account_move_views.xml",
        "views/account_move_line_view.xml",
        "views/res_partner_views.xml",
        "views/res_company_views.xml",
        "views/account_journal_views.xml",
        "views/account_report.xml",
        "views/l10n_latam_document_type_views.xml",
        "views/report_templates.xml",
        "views/report_invoice.xml",
    ],
    # "external_dependencies": {"python": ["python-stdnum==1.13"]}, removed in favor of another module
    "demo": [
        "demo/res_partner_demo.xml",
    ],
}
