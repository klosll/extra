# -*- coding: utf-8 -*-
# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3 or later (https://www.gnu.org/licenses/agpl.html).

from odoo import api, models
from odoo.api import NewId
from odoo.tools import float_compare


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    # Marca la escritura que hace este módulo para no reentrar en la
    # sincronización si provoca otro recálculo de qty_delivered.
    _klo_qty_sync_context = "klo_sale_qty_from_picking_sync"

    @api.depends("order_id.picking_ids.state", "move_ids.state", "move_ids.quantity")
    def _compute_qty_delivered(self):
        """Iguala la cantidad pedida a la entregada cuando ya no hay entregas
        pendientes, como hacía ``custom_p`` en la v14.

        Así, al validar el último albarán o al corregir las cantidades de un
        albarán ya validado, el pedido refleja la cantidad real, no solo la
        columna "Entregado". Las líneas de devolución (``return_qty``) las
        sincroniza ya ``sale_order_return``.
        """
        result = super()._compute_qty_delivered()
        if self.env.context.get(self._klo_qty_sync_context):
            return result
        precision = self.env["decimal.precision"].precision_get(
            "Product Unit of Measure"
        )
        for line in self:
            # En onchange las líneas son NewId: no se escribe en la BD.
            if isinstance(line.id, NewId) or line.qty_delivered_method != "stock_move":
                continue
            order = line.order_id
            if order.locked or not order.picking_ids:
                continue
            if "return_qty" in line._fields and line.return_qty:
                continue
            if not all(picking.state == "done" for picking in order.picking_ids):
                continue
            if (
                float_compare(
                    line.product_uom_qty,
                    line.qty_delivered,
                    precision_digits=precision,
                )
                == 0
            ):
                continue
            # En v14 qty_delivered era compute_sudo=True, así que la escritura
            # se hacía como superusuario. ``skip_procurement`` evita que el
            # write de v18 (que lanza las reglas de stock con cualquier cambio
            # de cantidad) cree albaranes o devoluciones por este ajuste.
            line.sudo().with_context(
                skip_procurement=True,
                **{self._klo_qty_sync_context: True},
            ).write({"product_uom_qty": line.qty_delivered})
        return result
