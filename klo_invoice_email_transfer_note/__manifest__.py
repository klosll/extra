# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
{
    "name": "KLO - Instrucciones de transferencia en correo de factura",
    "version": "18.0.1.0.0",
    "summary": "Muestra las instrucciones de pago solo en facturas con transferencia bancaria",
    "license": "AGPL-3",
    "author": "KLO Ingenieria Informatica S.L.L.",
    "website": "https://www.klo.es",
    "category": "Accounting",
    "depends": ["account_payment_partner"],
    "data": [
        "views/account_payment_mode_views.xml",
        "data/mail_template_data.xml",
    ],
    "post_init_hook": "post_init_hook",
    "installable": True,
    "auto_install": False,
}
