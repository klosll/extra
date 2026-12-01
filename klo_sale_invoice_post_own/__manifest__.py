# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
{
    "name": "KLO - Validar facturas de pedidos propios sin Facturación",
    "version": "18.0.1.0.0",
    "summary": "Permite validar las facturas en borrador de los pedidos propios a usuarios sin acceso a Facturación",
    "license": "AGPL-3",
    "author": "KLO Ingenieria Informatica S.L.L.",
    "website": "https://www.klo.es",
    "category": "Sales/Sales",
    "depends": ["sale"],
    "data": [
        "security/security.xml",
        "views/account_move_views.xml",
    ],
    "installable": True,
    "auto_install": False,
}
