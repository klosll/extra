# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
{
    "name": "KLO - Cantidades contadas en ajustes de inventario",
    "version": "18.0.1.0.0",
    "summary": "Añade el campo 'Cantidades contadas' al ajuste de inventario para pre-rellenar la cantidad contada (stock disponible o cero).",
    "license": "AGPL-3",
    "author": "KLO Ingenieria Informatica S.L.L.",
    "website": "https://www.klo.es",
    "category": "Inventory/Inventory",
    "depends": ["stock_inventory", "stock_inventory_at_date"],
    "data": [
        "views/stock_inventory_views.xml",
        "views/stock_quant_views.xml",
    ],
    "installable": True,
    "auto_install": False,
}
