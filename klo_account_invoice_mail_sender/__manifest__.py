# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
{
    "name": "KLO - Remitente y destinatarios del correo de factura",
    "version": "18.0.1.0.0",
    "summary": "Usa el remitente que lanza el envío y notifica solo a los destinatarios de la factura",
    "license": "AGPL-3",
    "author": "KLO Ingenieria Informatica S.L.L.",
    "website": "https://www.klo.es",
    "category": "Accounting",
    "depends": ["account", "mail"],
    "data": ["data/mail_template_data.xml"],
    "installable": True,
    "auto_install": False,
}
