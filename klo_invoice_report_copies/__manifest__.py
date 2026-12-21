# Copyright 2026 KLO Ingeniería Informatica S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
{
    "name": "KLO - Factura: Copias del informe QWeb",
    "version": "18.0.1.0.0",
    "summary": "Imprime N copias del QWeb de factura de cliente según parámetro de sistema",
    "description": "Añade el parámetro de sistema invoice_report_copies_number para controlar el número de copias del informe QWeb de facturas de cliente (out_invoice). El valor 1 produce 2 copias totales (original + 1 extra). Incluye campo editable en Ajustes > Facturas de cliente.",
    "license": "AGPL-3",
    "author": "KLO Ingenieria Informatica S.L.L.",
    "website": "https://www.klo.es",
    "category": "Accounting / Invoicing",
    "depends": ["account", "web"],
    "data": [
        "security/ir.model.access.csv",
        "data/system_parameters.xml",
        "views/res_config_settings.xml",
        "report/report_invoice.xml",
    ],
    "installable": True,
    "auto_install": False,
}
