# Copyright 2023 Tecnativa - Ernesto Tejeda
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

{
    "name": "Currency Rate Update: XE.com",
    "version": "18.0.1.0.0",  
    "category": "Accounting/Configuration",  
    "summary": "Update exchange rates using XE.com",
    "description": """
        This module allows automatic update of currency exchange rates
        using data from XE.com.
    """,
    "author": "Tecnativa, VentaX V-X Association (OCA)",
    "website": "https://github.com/OCA/currency",
    "license": "AGPL-3",
    "depends": [
        "currency_rate_update",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
}