# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
{
    "name": "KLO - Albarán de ruta sin entrega parcial",
    "version": "18.0.1.0.0",
    "summary": "Fija 'sin entrega parcial' (create_backorder='never') en los tipos de picking de ruta (camión)",
    "license": "AGPL-3",
    "author": "KLO Ingenieria Informatica S.L.L.",
    "website": "https://www.klo.es",
    "category": "Inventory/Inventory",
    "depends": [
        "stock",
    ],
    "data": [],
    "post_init_hook": "post_init_hook",
    "installable": True,
    "auto_install": False,
}
