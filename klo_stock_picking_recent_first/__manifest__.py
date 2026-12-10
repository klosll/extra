# -*- coding: utf-8 -*-
# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
{
    "name": "KLO Inventario - Albaranes por Fecha realizado reciente",
    "version": "18.0.1.0.0",
    "summary": "Restaura el orden de v14 (custom_date_done desc) en los "
               "listados de albaranes de todos los tipos de operación",
    "description": """
        HT02705 (ampliación a Inventario)

        En la v14 el módulo ``custom_p`` fijaba en ``stock.picking``
        ``_order = "custom_date_done desc, priority desc, scheduled_date asc,
        id desc"``, de forma que los albaranes salían del más reciente al más
        antiguo por "Fecha realizado". En la migración a v18 ``custom_p``
        quedó SIN INSTALAR (su ``button_validate`` usa APIs que ya no existen
        en el core), de modo que se aplica el orden del core de Odoo 18
        (``priority desc, scheduled_date asc, id desc``), que pone primero los
        de fecha prevista más antigua: al entrar desde los recuadros del
        resumen de inventario aparecía primero PR/PROCOX//00265 (2025).

        Este módulo restaura SOLO el orden de v14 a nivel de modelo, sin
        instalar ``custom_p`` ni tocar su lógica de validación. Afecta a todos
        los tipos de operación y a cualquier acción/vista que no declare su
        propio ``default_order`` (la acción del recuadro usa la vista estándar
        ``stock.picking.list``, sin ``default_order``).

        No define datos ni vistas: no modifica registros y es idempotente.
    """,
    "author": "KLO Ingeniería Informática S.L.L.",
    "website": "https://www.klo.es",
    "category": "Inventory/Inventory",
    "license": "AGPL-3",
    "depends": [
        "stock",
        "stock_picking_date_done",
    ],
    "data": [],
    "installable": True,
    "application": False,
    "auto_install": False,
}
