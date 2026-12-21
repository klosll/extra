# -*- coding: utf-8 -*-
# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3 or later (https://www.gnu.org/licenses/agpl.html).
{
    "name": "KLO Ventas - Cantidad del pedido desde los albaranes",
    "version": "18.0.1.0.0",
    "summary": "Al modificar las cantidades de un albarán validado se actualiza "
               "automáticamente la Cantidad del pedido, como en la v14",
    "description": """
        HT02761

        En la v14, cuando se modificaban las cantidades de las entregas de un
        pedido de venta confirmado (albarán ya validado y desbloqueado), el
        pedido actualizaba también su "Cantidad" (``product_uom_qty``), no solo
        la "Cantidad entregada" (``qty_delivered``): la adaptación vivía en
        ``custom_p`` (avz-odoo-addons), que en ``_compute_qty_delivered``
        igualaba ``product_uom_qty`` a ``qty_delivered`` cuando todos los
        albaranes del pedido estaban hechos.

        Ese módulo no está instalado en v18 (su ``button_validate`` y su
        ``create`` usan APIs que ya no existen), así que en v18 solo cambia la
        cantidad entregada: ``sale_order_return`` únicamente sincroniza las
        líneas con ``return_qty`` (devoluciones).

        Este módulo porta solo esa parte de ``custom_p``: para las líneas con
        método ``stock_move`` de pedidos con todos los albaranes en estado
        ``done``, la cantidad pedida pasa a ser la cantidad entregada. Cubre
        tanto la validación del último albarán como la edición posterior de las
        cantidades de un albarán ya validado. No crea ni migra datos: actúa
        sobre los recálculos de ``qty_delivered`` a partir de su instalación.
    """,
    "author": "KLO Ingeniería Informática S.L.L.",
    "website": "https://www.klo.es",
    "category": "Sales",
    "license": "AGPL-3",
    "depends": [
        "sale_stock",
    ],
    "data": [],
    "installable": True,
    "application": False,
    "auto_install": False,
}
