# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from odoo import SUPERUSER_ID, models


class AccountMove(models.Model):
    _inherit = "account.move"

    def action_post(self):
        """Valida facturas permitiendo a usuarios del grupo sin Facturación
        validar SOLO las facturas de sus propios pedidos de venta. La elevación
        a SUPERUSER queda estrictamente limitada a esas facturas propias."""
        user = self.env.user
        can_bypass = (
            user.has_group("klo_sale_invoice_post_own.group_sale_invoice_post_own")
            and not user.has_group("account.group_account_invoice")
        )

        # Usuario que no está en el grupo especial (o que ya puede facturar):
        # se comporta exactamente como el flujo estándar de Odoo.
        if not can_bypass:
            return super().action_post()

        # Separamos las facturas propias del usuario de las ajenas. Solo las
        # propias podrán eludir la comprobación de account.group_account_invoice.
        own = self.filtered(lambda move: move._is_own_sale_invoice(user))
        others = self - own

        # Sin facturas propias en el lote: comportamiento estándar, sin elevación.
        if not own:
            return super().action_post()

        # Facturas propias: se validan como SUPERUSER para eludir la comprobación
        # de account.group_account_invoice que realiza account.move._post().
        # La elevación queda acotada EXCLUSIVAMENTE al conjunto "own".
        own.with_user(SUPERUSER_ID).action_post()

        # Facturas ajenas: se validan con los permisos normales (sin elevación),
        # de modo que si el usuario no puede validarlas recibirá el AccessError.
        if others:
            super(AccountMove, others).action_post()

        return False

    def _is_own_sale_invoice(self, user):
        """Indica si la factura pertenece a un pedido de venta del que `user`
        es vendedor (sale.order.user_id) o creador (sale.order.create_uid)."""
        self.ensure_one()
        orders = self.line_ids.sale_line_ids.order_id
        return any(order.user_id == user or order.create_uid == user for order in orders)
