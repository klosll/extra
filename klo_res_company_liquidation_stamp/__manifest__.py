# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
{
    "name": "KLO - Res Company Liquidation Stamp",
    "version": "18.0.1.0.0",
    "summary": "Alinea los campos de res.company presentes en Odoo 14 y ausentes en Odoo 18",
    "license": "AGPL-3",
    "author": "KLO Ingenieria Informatica S.L.L.",
    "website": "https://www.klo.es",
    "category": "Generic Modules",
    "depends": ["base", "batch_liquidation_report"],
    "data": [
        "views/res_company_view.xml",
        "report/liquidation_account_move_report.xml",
    ],
    "installable": True,
    "auto_install": False,
}
