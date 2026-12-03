# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class StockInventory(models.Model):
    _inherit = "stock.inventory"

    klo_prefill_counted_quantity = fields.Selection(
        string="Cantidades contadas",
        help="Permite iniciar el ajuste con una cantidad contada pre-rellenada "
        "para cada línea, o con todas las cantidades contadas a cero.",
        default="counted",
        selection=[
            ("counted", "Por defecto al stock disponible"),
            ("zero", "Por defecto a cero"),
        ],
    )

    def action_state_to_in_progress(self):
        res = super().action_state_to_in_progress()
        if self.klo_prefill_counted_quantity == "zero":
            self.stock_quant_ids.write({"inventory_quantity": 0})
        elif self.klo_prefill_counted_quantity == "counted":
            for quant in self.stock_quant_ids:
                quant.write({"inventory_quantity": quant.quantity})
        return res
