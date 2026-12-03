# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import models


class StockQuant(models.Model):
    _inherit = "stock.quant"

    def action_reset_counted_quantity(self):
        """Establece la cantidad contada (inventory_quantity) a 0 en los registros
        seleccionados. Réplica de la acción 'Set counted quantities to 0' de Odoo 14."""
        self.write(
            {
                "inventory_quantity": 0,
                "inventory_quantity_set": True,
            }
        )
