# -*- coding: utf-8 -*-
# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3 or later (https://www.gnu.org/licenses/agpl.html).
{
    "name": "KLO Ventas - Detalle de cambios de líneas en el chatter",
    "version": "18.0.1.0.0",
    "summary": "El chatter del pedido indica el artículo, la cantidad y el "
               "precio modificados (valor anterior -> nuevo), también en "
               "presupuestos",
    "description": """
        HT02694

        En el chatter de un presupuesto/pedido de venta de v18 solo aparecen
        los campos trackeados de la cabecera (Total, Base imponible, Estado,
        Fecha de entrega...). Al cambiar la cantidad o el precio de una línea
        no se indica qué artículo se ha tocado ni el valor anterior y el nuevo,
        que es lo que se veía en la v14.

        Causa: ``sale.order.line`` no hereda de ``mail.thread`` y ninguno de
        sus campos está trackeado; el único aviso del core es
        ``_update_line_quantity()``, que ``write()`` llama SOLO para líneas en
        estado ``sale`` (pedido confirmado) y SOLO cuando se escribe
        ``product_uom_qty``. Los presupuestos se editan en borrador, y un
        cambio de ``price_unit`` no se registra nunca, así que el chatter se
        queda con el seguimiento de ``amount_total`` / ``amount_untaxed``.

        Este módulo registra en el chatter del pedido, como nota interna, las
        modificaciones de las líneas en cualquier estado: artículo y, para
        cada campo cambiado, su etiqueta y el valor anterior -> nuevo
        (Producto, Cantidad, UdM, Precio unitario, Descuento e Impuestos).
        Cuando solo ha cambiado la cantidad se reproduce literalmente el
        mensaje de la v14 («La cantidad pedida ha sido actualizada. /
        Cantidad pedida: X -> Y / Cantidad entregada / Cantidad facturada»),
        evitando duplicados con ``_update_line_quantity()`` del core; cuando
        además hay cambios de precio, descuento, producto... se usa un
        formato detallado con todos los campos.
    """,
    "author": "KLO Ingeniería Informática S.L.L.",
    "website": "https://www.klo.es",
    "category": "Sales",
    "license": "AGPL-3",
    "depends": [
        "sale",
    ],
    "data": [],
    "installable": True,
    "application": False,
    "auto_install": False,
}
